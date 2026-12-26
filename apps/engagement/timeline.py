"""Customer activity projection. Keep private text out of the combined query."""
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import F, Q, Value
from django.db.models.functions import Cast, TruncDate
from django.http import Http404
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from apps.subscriptions.policy import policy
from apps.trading.models import Contact, Document
from .models import ConsentEvent, Delivery, FollowUp, Profile
from .services import available, consent, scope


LABELS = {
    "sale": ("Sale", "বিক্রি"), "collection": ("Payment received", "বাকি আদায়"),
    "sale_return": ("Sales return", "পণ্য ফেরত"), "book_collect": ("Payment received", "বাকি আদায়"),
    "opening_ar": ("Opening due", "শুরুর বাকি"), "reverse": ("Entry reversed", "হিসাব উল্টে দেওয়া হয়েছে"),
    "follow": ("Follow-up due", "যোগাযোগের নির্ধারিত দিন"),
    "consent": ("Contact preferences", "যোগাযোগের অনুমতি"),
    "email": ("Scheduled email", "ইমেইল পাঠানোর দিন"), "sms": ("Scheduled SMS", "এসএমএস পাঠানোর দিন"),
    "pending": ("Waiting", "অপেক্ষায়"), "sending": ("Sending", "পাঠানো হচ্ছে"),
    "sent": ("Sent", "পাঠানো হয়েছে"), "suppressed": ("Withheld", "পাঠানো হয়নি"),
    "failed": ("Failed", "ব্যর্থ"), "uncertain": ("Unconfirmed", "নিশ্চিত নয়"),
    "simulated": ("Simulation", "পরীক্ষামূলক"),
}


def project(rows, group, day, kind, *, status=None, amount=None, email=None, sms=None, done=None):
    # Align the selected columns across querysets without serializing model instances.
    blank_flag = Cast(Value(None), FollowUp._meta.get_field("done"))
    return rows.order_by().values(
        event_day=day, category=Value(group), event_kind=kind, event_id=F("pk"),
        event_status=status if status is not None else Value(""),
        currency_code=F("currency") if group == "ledger" else Value(""),
        event_amount=amount if amount is not None else Cast(Value(None), Document._meta.get_field("total")),
        email_allowed=email if email is not None else blank_flag,
        completed=done if done is not None else blank_flag,
        sms_allowed=sms if sms is not None else blank_flag,
    )


@login_required
@never_cache
@require_GET
def history(request, business, branch, pk):
    if max(business, branch, pk) >= 2**63:
        raise Http404
    ctx = scope(request.user, request.session, business, branch, "profile")
    customer = get_object_or_404(Contact, business=ctx.business, customer=True, pk=pk)
    where = {"business": ctx.business, "branch": ctx.branch}
    profile = Profile.objects.filter(**where, contact=customer).only(
        "pk", "email", "phone", "email_consent", "sms_consent", "revision").first()
    ledger = ctx.allows("trade.view") and policy(ctx.business).permits("purchasing", "read")
    channels = []
    if profile and "schedule" in available(ctx):
        channels = [channel for channel in ("email", "sms") if consent(profile, channel)]

    follow = FollowUp.objects.filter(**where, lead__business=ctx.business,
                                     lead__branch=ctx.branch, lead__contact=customer)
    sources = {"follow": project(follow, "follow", F("due"), Value("follow"), done=F("done"))}
    if profile:
        changes = ConsentEvent.objects.filter(**where, profile=profile)
        sources["consent"] = project(changes, "consent", TruncDate("created"), Value("consent"),
                                     email=F("email_consent"), sms=F("sms_consent"))
    if channels:
        jobs = Delivery.objects.filter(**where, profile=profile, revision=profile.revision,
                                       template__business=ctx.business, template__branch=ctx.branch,
                                       template__channel__in=channels)
        sources["messages"] = project(jobs, "messages", TruncDate("due"), F("template__channel"),
                                      status=F("state"))
    if ledger:
        docs = ctx.documents(Document.objects.filter(
            contact=customer, postingevent__business=ctx.business
        )).filter(Q(source=None) | Q(source__business=ctx.business, source__branch=ctx.branch))
        docs = docs.filter(Q(operation__in=("sale", "sale_return", "collection", "book_collect", "opening_ar")) |
                           Q(operation="reverse", source__operation__in=("book_collect", "opening_ar"),
                             source__contact=customer))
        if not ctx.full_branch():
            docs = docs.exclude(operation="reverse", source__operation="book_collect")
        sources["ledger"] = project(docs, "ledger", F("date"), F("operation"), amount=F("total"))

    selected = request.GET.get("kind", "")
    if selected and selected not in sources:
        raise Http404
    parts = [rows for key, rows in sources.items() if not selected or key == selected]
    items = parts[0].union(*parts[1:], all=True) if len(parts) > 1 else parts[0]
    items = items.order_by("-event_day", "category", "-event_id")
    page = Paginator(items, 25).get_page(request.GET.get("page"))
    bn = request.LANGUAGE_CODE == "bn"
    for row in page:
        row["label"] = LABELS[row["event_kind"]][bn]
        row["state"] = LABELS.get(row["event_status"], ("Unknown", "অজানা"))[bn]
    return render(request, "engagement/history.html", {
        "ctx": ctx, "customer": customer.name, "customer_id": customer.pk,
        "groups": tuple(sources), "selected": selected, "page": page,
        "partial": ledger and not ctx.full_branch(), "today": timezone.localdate(),
        "email": bool(profile and profile.email_consent), "sms": bool(profile and profile.sms_consent),
        "has_profile": bool(profile), "ledger": ledger,
    })
