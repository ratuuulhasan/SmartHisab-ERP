from functools import wraps
from uuid import uuid4

from django.conf import settings as django_settings
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import connection, transaction
from django.db.models import Exists, OuterRef, Prefetch, Sum, Q
from django.http import Http404, HttpResponse, JsonResponse
from django.views.decorators.cache import never_cache
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from apps.accounting.templatetags.books_ui import ui
from apps.authentication.models import User
from apps.tenants.models import Business
from apps.tenants.services import open_business
from . import analytics, billing, forms, health, portal, presentation, support
from .gateways import available
from .models import (Account, Announcement, Coupon, Edition, Event, Invoice, Payment, PlatformSettings,
                     ConfirmedRefund, Coverage, Reply, SupportGrant, Ticket)
from .policy import audit, policy, require_access, usage


def platform(view):
    @login_required
    @wraps(view)
    def checked(request, *args, **kwargs):
        billing.operator(request.user)
        return view(request, *args, **kwargs)
    return checked


def owner_business(request, pk):
    if request.session.get("business") != pk:
        raise PermissionDenied("Select this business first.")
    return billing.owner(request.user, pk)


def edit_form(request, title, form, save, success, *, portal=False):
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                save(form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, " ".join(exc.messages))
        else:
            return redirect(success)
    if not portal:
        action = request.resolver_match.kwargs["action"]
        return render(request, "subscriptions/owner_form.html", {
            "title": title, "action": action, "back": success,
            "form": presentation.display_form(form, action),
            "submit_label": presentation.ACTIONS[action][request.LANGUAGE_CODE == "bn"],
        })
    return render(request, "subscriptions/form.html", {"form": form, "title": title, "portal": portal})


@platform
@never_cache
@require_GET
def system_health(request):
    from .provider_status import configuration
    return render(request, "subscriptions/health.html", {**health.details(), "provider_groups": configuration()})


@platform
@never_cache
def dashboard(request):
    now = timezone.now()
    states, _, _ = analytics.snapshot(request.user, now)
    latest = Coverage.objects.filter(starts__lte=now).select_related("edition__package").order_by("-starts", "-pk")[:1]
    rows = Business.objects.select_related("owner").prefetch_related(
        Prefetch("coverage_set", queryset=latest, to_attr="latest_terms")
    ).order_by("name", "pk")
    pending = Payment.objects.filter(status="pending")
    tickets = Ticket.objects.filter(closed=False)
    search = request.GET.get("q", "").strip()
    if search:
        rows = rows.filter(name__icontains=search)
    receipts = Payment.objects.filter(status="verified").values("currency").annotate(total=Sum("amount")).order_by("currency")
    return render(request, "subscriptions/platform.html", {
        "sandbox_enabled": django_settings.ENABLE_PROVIDER_SIMULATIONS,
        "monitoring": health.summary(now),
        "businesses": Paginator(rows, 30).get_page(request.GET.get("page")), "search": search,
        "business_count": sum(states.values()), "states": [{"state": k, "total": v} for k, v in sorted(states.items())],
        "pending_count": pending.count(), "ticket_count": tickets.count(),
        "receipts": receipts, "payments": pending.defer("evidence").select_related("invoice__business").order_by("pk")[:50],
        "editions": Edition.objects.filter(sellable=True).select_related("package").prefetch_related("price_set"),
        "events": Event.objects.select_related("actor", "business").order_by("-pk")[:30],
        "tickets": tickets.select_related("business").order_by("pk")[:50],
        "coupons": Coupon.objects.filter(ends__gt=timezone.now()).order_by("code"),
    })


@platform
def configure(request, action):
    post = request.POST if request.method == "POST" else None
    if action == "plan":
        return edit_form(request, "Publish package revision", forms.PublishForm(post),
                         lambda v: billing.publish(request.user, v), "platform:dashboard", portal=True)
    if action == "business":
        def create(values):
            user = get_object_or_404(User, email=values["owner_email"].lower(), is_active=True)
            business = open_business(user, values["name"])
            audit(request.user, business, "platform.onboard", user.pk)
        return edit_form(request, "Register business", forms.OnboardForm(post), create, "platform:dashboard", portal=True)
    if action == "settings":
        config = PlatformSettings.objects.filter(pk=1).first() or PlatformSettings(pk=1)
        form = forms.SettingsForm(post, instance=config)
    elif action == "coupon":
        form = forms.CouponForm(post)
    elif action == "announcement":
        form = forms.AnnouncementForm(post)
    else:
        raise Http404
    def save(values):
        row = form.save()
        audit(request.user, None, "platform." + action, row.pk)
    return edit_form(request, action.capitalize(), form, save, "platform:dashboard", portal=True)


@platform
def business_detail(request, pk):
    business = get_object_or_404(Business, pk=pk)
    terms = policy(business)
    return render(request, "subscriptions/business.html", {
        "business": business, "terms": terms, "usage": usage(business, terms), "trial": forms.TrialForm(),
        "invoices": Invoice.objects.filter(business=business).order_by("-pk"),
        "payments": Payment.objects.filter(invoice__business=business).defer("evidence").order_by("-pk"),
    })


@platform
@require_POST
def business_action(request, pk, action):
    if action == "trial":
        form = forms.TrialForm(request.POST)
        return edit_form(request, "Start trial", form, lambda v: billing.start_trial(request.user, pk, v["edition"]),
                         f"/platform/business/{pk}/", portal=True)
    if action not in ("activate", "suspend", "cancel"):
        raise Http404
    billing.business_status(request.user, pk, action)
    return redirect("platform:business", pk=pk)


@platform
@never_cache
def verify(request, pk):
    payment = get_object_or_404(Payment.objects.defer("evidence").select_related("invoice__business"), pk=pk)
    form = forms.VerificationForm(request.POST if request.method == "POST" else None)
    # Translate displayed choices only. Validation still uses the original decision codes.
    decision = form.fields["decision"]
    decision.widget.choices = [(value, ui(label)) for value, label in decision.choices]
    if form.is_valid():
        try:
            billing.review(request.user, pk, form.cleaned_data["decision"] == "approve", form.cleaned_data["reason"])
        except ValidationError as exc:
            form.add_error(None, " ".join(exc.messages))
        else:
            return redirect("platform:dashboard")
    return render(request, "subscriptions/review.html", {"payment": payment, "form": form})


@platform
@never_cache
def proof(request, pk):
    payment = get_object_or_404(Payment, pk=pk, evidence__isnull=False)
    audit(request.user, payment.invoice.business, "payment.proof_view", pk)
    response = HttpResponse(bytes(payment.evidence), content_type="image/png")
    response["Content-Security-Policy"] = "default-src 'none'; sandbox"
    response["X-Content-Type-Options"] = "nosniff"
    return response


@login_required
@never_cache
def document(request, pk, target, kind):
    business = owner_business(request, pk)
    invoice = get_object_or_404(Invoice, business=business, pk=target)
    payment = None
    if kind == "receipt":
        payment = get_object_or_404(Payment.objects.defer("evidence"), invoice=invoice,
                                    invoice__status="paid", status="verified")
    elif kind != "invoice":
        raise Http404
    response = render(request, "subscriptions/document.html", {"invoice": invoice, "payment": payment})
    number = payment.pk if payment else invoice.pk
    response["Content-Disposition"] = f'attachment; filename="subscription-{kind}-{number}.html"'
    return response


@login_required
@never_cache
def account(request, pk):
    business = owner_business(request, pk)
    terms = policy(business)
    details = portal.details(business, terms)
    scoped = Invoice.objects.filter(business=business).annotate(
        awaiting=Exists(Payment.objects.filter(invoice_id=OuterRef("pk"), status="pending")))
    # The next action must not disappear when browsing another history page or status.
    outstanding = scoped.filter(status="open").order_by("-pk").first()
    history = scoped.select_related(
        "price__edition__package", "coverage").prefetch_related(
            Prefetch("payment_set", queryset=Payment.objects.defer("evidence").order_by("-pk")),
            "sandbox_attempts").order_by("-pk")
    status = request.GET.get("status", "")
    if status in ("open", "paid", "void"):
        history = history.filter(status=status)
    else:
        status = ""
    return render(request, "subscriptions/account.html", {"business": business, "terms": terms,
        **details, "plans": list(presentation.offer_cards(portal.choices(details["last"]))),
        "status": status, "outstanding": outstanding,
        "usage": usage(business, terms) if terms.permits(mode="read") else [], "export_allowed": terms.permits(mode="export"),
        "renew": presentation.display_form(forms.RenewalForm(initial={"key": uuid4()}), "renew"), "sandbox": list(available(pk)),
        "invoices": Paginator(history, 10).get_page(request.GET.get("page")),
        "grants": SupportGrant.objects.filter(business=business, revoked=False, ends__gt=timezone.now()).select_related("operator"),
        "tickets": Ticket.objects.filter(business=business).order_by("-pk")})


@login_required
@never_cache
def account_form(request, pk, action, target=None):
    business = owner_business(request, pk)
    post = request.POST if request.method == "POST" else None
    done = f"/billing/{pk}/"
    if action == "preferences":
        form = forms.PreferencesForm(post, initial=portal.preferences(business))
        return edit_form(request, "Billing and expiry reminders", form,
                         lambda v: portal.update(request.user, pk, v), done)
    if action == "cancellation":
        return edit_form(request, "Request subscription cancellation", forms.CancellationForm(post),
                         lambda v: portal.cancel_request(request.user, pk, v["reason"]), done)
    if action == "schedule":
        settings = Account.objects.get(business=business)
        form = forms.ScheduleForm(post, initial={"price": settings.renewal_price_id, "lead_days": settings.renewal_lead_days})
        return edit_form(request, "Schedule renewal invoices", form,
                         lambda v: billing.recurring(request.user, pk, v["price"], v["lead_days"]), done)
    if action == "renew":
        return edit_form(request, "Request renewal", forms.RenewalForm(post, initial={"key": uuid4()}),
            lambda v: billing.issue(request.user, pk, v["price"].pk, v["key"], v["coupon"]), done)
    if action == "receipt":
        invoice = get_object_or_404(Invoice, business=business, pk=target)
        methods = billing.methods()
        form = forms.ReceiptForm(methods, post, request.FILES or None,
                                 initial={"amount": invoice.total, "currency": invoice.currency})
        if form.is_valid():
            try:
                billing.submit(request.user, pk, invoice.pk, **form.cleaned_data)
            except ValidationError as exc:
                form.add_error(None, " ".join(exc.messages))
            else:
                return redirect(done)
        return render(request, "subscriptions/payment.html", {"invoice": invoice, "form": presentation.display_form(form, action),
            "methods": methods, "pending": invoice.payment_set.filter(status="pending").exists()})
    if action == "withdraw":
        invoice = get_object_or_404(Invoice, business=business, pk=target)
        return edit_form(request, f"Withdraw invoice {invoice.pk}", forms.ConfirmWithdrawal(post),
                         lambda _: billing.void_invoice(request.user, pk, invoice.pk), done)
    if action == "ticket":
        return edit_form(request, "Open support ticket", forms.TicketForm(post, request.FILES or None),
                         lambda v: support.ticket(request.user, pk, v), done)
    if action == "grant":
        return edit_form(request, "Authorize read-only support summary", forms.GrantForm(post),
                         lambda v: support.grant(request.user, pk, v), done)
    raise Http404


@login_required
@require_POST
@transaction.atomic
def revoke(request, pk, target):
    business = owner_business(request, pk)
    row = get_object_or_404(SupportGrant.objects.select_for_update(), business=business, pk=target)
    row.revoked = True
    row.save(update_fields=["revoked"])
    audit(request.user, business, "support.revoke", row.pk)
    return redirect("billing", pk=pk)


@login_required
@never_cache
def tickets(request, target, pk=None):
    if pk is None:
        billing.operator(request.user)
        row = get_object_or_404(Ticket, pk=target)
    else:
        business = owner_business(request, pk)
        row = get_object_or_404(Ticket, pk=target, business=business)
    form = forms.ReplyForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and (request.POST.get("close") or form.is_valid()):
        try:
            body = None if request.POST.get("close") else form.cleaned_data["body"]
            support.respond(request.user, target, pk, body, form.cleaned_data.get("attachment") if body else None)
        except ValidationError as exc:
            form.add_error(None, " ".join(exc.messages))
        else:
            return redirect(request.path)
    replies = row.reply_set.defer("attachment").annotate(has_file=Q(attachment__isnull=False)).order_by("pk")
    return render(request, "subscriptions/ticket.html", {"ticket": row, "form": presentation.display_form(form, "reply"), "replies": replies, "owner_pk": pk})


@login_required
@never_cache
def attachment(request, target, reply, pk=None):
    scope = Reply.objects.filter(ticket_id=target, attachment__isnull=False).select_related("ticket__business")
    if pk is None:
        billing.operator(request.user)
    else:
        scope = scope.filter(ticket__business=owner_business(request, pk))
    row = get_object_or_404(scope, pk=reply)
    audit(request.user, row.ticket.business, "support.download", row.pk)
    response = HttpResponse(bytes(row.attachment), content_type="image/png")
    response["Content-Disposition"] = f'attachment; filename="support-{reply}.png"'
    response["X-Content-Type-Options"] = "nosniff"
    return response


@platform
@never_cache
def queue(request):
    rows = Ticket.objects.select_related("business").order_by("-pk")
    status = request.GET.get("status", "open")
    if status != "all":
        rows = rows.filter(closed=status == "closed")
    for key in ("category", "priority"):
        if request.GET.get(key):
            rows = rows.filter(**{key: request.GET[key]})
    return render(request, "subscriptions/queue.html", {
        "rows": Paginator(rows, 30).get_page(request.GET.get("page")), "status": status,
        "categories": Ticket.CATEGORIES, "priorities": Ticket.PRIORITIES})


@platform
@never_cache
def revenue(request):
    data = analytics.report(request.user)
    data["payments"] = Paginator(Payment.objects.filter(status="verified").defer("evidence")
        .select_related("invoice__business").order_by("-pk"), 25).get_page(request.GET.get("page"))
    data["refunds"] = ConfirmedRefund.objects.select_related("payment").defer("payment__evidence").order_by("-pk")[:25]
    return render(request, "subscriptions/analytics.html", data)


@platform
@never_cache
def refund(request):
    return edit_form(request, "Record an external refund", forms.RefundForm(request.POST or None),
                     lambda v: analytics.record_refund(request.user, **v), "platform:analytics", portal=True)


@login_required
def inspect(request, target):
    return render(request, "subscriptions/summary.html", support.inspect(request.user, target))


@login_required
@never_cache
def export(request, pk):
    from .portability import download
    outermost = connection.get_autocommit()
    with transaction.atomic():
        if outermost:
            with connection.cursor() as cursor:
                cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        business = owner_business(request, pk)
        require_access(business, mode="export")
        data = {"business": business.name, "branches": list(business.branch_set.values("id", "name")),
                "warehouses": list(business.warehouse_set.values("id", "name", "branch_id")),
                "roles": list(business.role_set.values("id", "name", "grants")),
                "memberships": list(business.membership_set.values("id", "user__email", "active", "role_id")),
                "warehouse_access": list(business.warehouseaccess_set.values(
                    "assignment__membership_id", "branch_id", "warehouse_id")),
                "branch_access": list(business.branchaccess_set.values("membership_id", "branch_id"))}
        response = download(business, data)
    try:
        with transaction.atomic():
            billing.lock_business(pk)
            business = owner_business(request, pk)
            require_access(business, mode="export")
            audit(request.user, business, "workspace.export", pk)
    except Exception:
        if response.streaming:
            response.close()
        raise
    response["Content-Disposition"] = f'attachment; filename="workspace-{pk}.json"'
    return response
