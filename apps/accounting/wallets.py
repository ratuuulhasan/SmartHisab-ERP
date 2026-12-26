"""Shop-side evidence only. Call inside the tenant's locked posting transaction."""
from decimal import Decimal
import re

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db.models import Q, Sum
from django.utils import timezone

from apps.trading.models import JournalTransfer
from .chart import WALLETS
from .models import WalletEntry


def normalize(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{4,64}", value.strip()):
        raise ValidationError("Enter the confirmed wallet transaction ID.")
    return value.strip().upper()


def prepare(data):
    if not any(key in data for key in ("wallet", "wallet_amount", "wallet_reference", "wallet_fee")):
        return Decimal(0)
    if not settings.SHOP_WALLETS_ENABLED or data.get("wallet") not in WALLETS or not data.get("wallet_amount"):
        raise ValidationError("Select a wallet and enter the amount received.")
    if "wallet_fee" not in data or data["wallet_fee"] >= data["wallet_amount"]:
        raise ValidationError("Enter the actual charge, or zero if there was no charge.")
    data["wallet_reference"] = normalize(data.get("wallet_reference"))
    return data["wallet_amount"]


def evidence(doc, provider, reference, amount, fee=0):
    if not settings.SHOP_WALLETS_ENABLED or provider not in WALLETS:
        raise ValidationError("Wallet recording is unavailable.")
    reference = normalize(reference)
    from apps.pos.models import WalletRequest
    if doc.operation not in ("sale", "collection") and WalletRequest.objects.filter(
            business=doc.business, provider=provider, reference=reference, status="pending").exists():
        raise ValidationError("This wallet transaction is pending confirmation.")
    if WalletEntry.objects.filter(business=doc.business, provider=provider, reference=reference).exists():
        raise ValidationError("This wallet transaction was already recorded.")
    return WalletEntry.objects.create(document=doc, business=doc.business, provider=provider,
                                      reference=reference, amount=amount, fee=fee)


def require_funds(ctx, name, value, day):
    if day != timezone.localdate():
        raise ValidationError("Record wallet withdrawals on the current business date.")
    from .money import balance
    rows = JournalTransfer.objects.filter(business=ctx.business, document__branch=ctx.branch,
                                          document__postingevent__isnull=False, document__date__lte=day)
    if value > rows.aggregate(available=balance(name))["available"]:
        raise ValidationError("Insufficient wallet balance in this branch.")


def refund(ctx, source, doc, method, reference, value, exchanged, reserved_card=0):
    if not value:
        if reference:
            raise ValidationError("No wallet refund is due.")
        return
    entries = WalletEntry.objects.filter(business=ctx.business, document__branch=ctx.branch,
                                         document__postingevent__isnull=False)
    paid = entries.filter(Q(document=source) | Q(document__source=source, document__operation="collection"))
    if method not in WALLETS and not paid.exists():
        if reference:
            raise ValidationError("Unexpected wallet reference.")
        return
    refunded = entries.filter(document__source=source, document__operation="sale_return")
    if method in WALLETS:
        paid = paid.filter(provider=method)
        refunded = refunded.filter(provider=method)
    remaining = (paid.aggregate(n=Sum("amount", default=0))["n"]
                 - refunded.aggregate(n=Sum("amount", default=0))["n"])
    if method in WALLETS:
        if value > remaining:
            raise ValidationError("Refund exceeds the original wallet payment.")
        require_funds(ctx, WALLETS[method], value, doc.date)
        evidence(doc, method, reference, value)
    else:
        # Non-wallet refunds cannot consume money still owed back to a wallet.
        from apps.pos.services import outstanding
        from apps.corrections.models import Settlement
        previous = Settlement.objects.filter(business=ctx.business, document__source=source)
        settled = previous.aggregate(n=Sum("document__total", default=0))["n"]
        available = source.total - settled - outstanding(source.receipt) - exchanged
        if reference or value > available - remaining - reserved_card:
            raise ValidationError("Refund the wallet portion to its original wallet.")
