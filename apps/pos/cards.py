"""Manual merchant card settlement. No cardholder identifiers or gateway calls."""
import hashlib
from decimal import Decimal
from uuid import NAMESPACE_URL, uuid5

from django import forms
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Exists, OuterRef, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from apps.accounting.calendar import require_open
from apps.corrections.models import Settlement
from apps.subscriptions.policy import policy, require_access
from apps.trading.models import Document, PostingEvent
from apps.trading.services import entry
from .models import Receipt
from .services import audit, outstanding, scope


def validate_refund(ctx, source, method, amount, exchanged):
    paid = Receipt.objects.filter(business=ctx.business, document__branch=ctx.branch,
        document__postingevent__isnull=False, card__gt=0).filter(
            Q(document=source) | Q(document__source=source, document__operation="collection"))
    gross = paid.aggregate(value=Sum("card", default=0))["value"]
    if not gross and method != "card":
        return Decimal(0)
    prior = Settlement.objects.filter(business=ctx.business, document__source=source).aggregate(
        refunded=Sum("card", default=0), returned=Sum("document__total", default=0))
    remaining = gross - prior["refunded"]
    if method == "card":
        if not ctx.owner:
            raise PermissionDenied
        if not amount or amount > remaining:
            raise ValidationError("Check the amount originally paid by card.")
    elif amount:
        available = source.total - prior["returned"] - outstanding(source.receipt) - exchanged
        if amount > max(0, available - remaining):
            raise ValidationError("The owner must verify the card refund from Bank.")
    return remaining if method != "card" else Decimal(0)


def owner(user, session, business, branch, write=False):
    ctx = scope(user, session, business, branch, write=write)
    if not ctx.owner:
        raise PermissionDenied
    require_access(ctx.business, "accounting", "write" if write else "read")
    return ctx


def payments(ctx):
    return Receipt.objects.filter(business=ctx.business, card__gt=0, document__in=ctx.documents(
        Document.objects.filter(operation__in=("sale", "collection"), postingevent__isnull=False)))


def deposits(ctx):
    return Document.objects.filter(business=ctx.business, branch=ctx.branch, operation="card_settle",
                                   postingevent__isnull=False)


class Deposit(forms.Form):
    payment = forms.IntegerField(min_value=1, max_value=2**63 - 1)
    fee = forms.DecimalField(min_value=Decimal(0), max_digits=18, decimal_places=2)
    verified = forms.BooleanField()


@transaction.atomic
def settle(user, session, business, branch, raw):
    ctx = owner(user, session, business, branch, write=True)
    form = Deposit(raw)
    if not form.is_valid() or raw.get("verified") not in ("on", True):
        raise ValidationError("Confirm the deposit and actual fee.")
    fee = abs(form.cleaned_data["fee"])
    receipt = get_object_or_404(payments(ctx).select_for_update(), pk=form.cleaned_data["payment"])
    source = receipt.document
    if fee >= receipt.card:
        raise ValidationError("The fee must be less than the card amount.")
    digest = hashlib.sha256(f"card:{source.pk}:{fee:.2f}".encode()).hexdigest()
    prior = deposits(ctx).filter(source=source).first()
    if prior:
        if prior.digest != digest:
            raise ValidationError("This card payment has already been settled.")
        return prior
    day = timezone.localdate()
    require_open(ctx.business, day)
    doc = Document.objects.create(business=ctx.business, branch=ctx.branch, actor=user,
        warehouse=source.warehouse, source=source, date=day, operation="card_settle",
        key=uuid5(NAMESPACE_URL, f"smarthisab:card:{source.pk}"), digest=digest, total=receipt.card)
    entry(doc, "Bank", "Card clearing", receipt.card - fee)
    entry(doc, "Card fees", "Card clearing", fee)
    PostingEvent.objects.create(business=ctx.business, document=doc)
    audit(ctx, user, "card_settle", doc.pk)
    return doc


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def queue(request, business, branch):
    ctx = owner(request.user, request.session, business, branch)
    error = False
    if request.method == "POST":
        try:
            settle(request.user, request.session, business, branch, request.POST)
        except ValidationError:
            error = True
        else:
            return redirect("pos-cards", business, branch)
    pending = payments(ctx).exclude(Exists(deposits(ctx).filter(source_id=OuterRef("document_id"))))
    history = request.GET.get("history") == "1"
    if history:
        rows = deposits(ctx).select_related("source__receipt").annotate(
            fee=Sum("journal__amount", filter=Q(journal__debit__name="Card fees"), default=0),
            net=Sum("journal__amount", filter=Q(journal__debit__name="Bank"), default=0))
    else:
        rows = pending.select_related("document")
    terms = policy(ctx.business)
    return render(request, "pos/cards.html", {
        "ctx": ctx, "history": history, "error": error,
        "can_settle": terms.permits("pos", "write") and terms.permits("accounting", "write"),
        "pending": pending.aggregate(total=Sum("card", default=0))["total"],
        "page": Paginator(rows.order_by("-pk"), 20).get_page(request.GET.get("page")),
    })
