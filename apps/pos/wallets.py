"""Owner verification of recorded shop payments. No external provider calls."""
from decimal import localcontext

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods
from rest_framework.exceptions import ValidationError as InputError

from .models import WalletRequest
from .services import _post, audit, scope


def visible(ctx):
    rows = WalletRequest.objects.filter(business=ctx.business, shift__register__warehouse__in=ctx.locations())
    if not ctx.owner:
        rows = rows.filter(shift__cashier_id=ctx.membership.user_id)
    return rows


@transaction.atomic
def decide(user, session, business, branch, pk, decision):
    ctx = scope(user, session, business, branch, write=True)
    if not ctx.owner or decision not in ("approve", "reject"):
        raise PermissionDenied
    row = get_object_or_404(visible(ctx).select_for_update(), pk=pk)
    status = "approved" if decision == "approve" else "rejected"
    if row.status == status:
        return row
    if row.status != "pending":
        raise ValidationError("This payment was already reviewed.")
    if decision == "approve":
        if not settings.SHOP_WALLETS_ENABLED:
            raise PermissionDenied
        cashier = row.shift.cashier
        original = scope(cashier, {"business": business, "branch": branch}, business, branch, write=True)
        with localcontext() as precision:
            precision.prec = 50
            receipt = _post(original, cashier, row.operation, row.payload, approval=row)
        row.document_id = receipt.document_id
    row.status, row.reviewer, row.decided = status, user, timezone.now()
    row.save(update_fields=["status", "reviewer", "decided", "document"])
    audit(ctx, user, "wallet." + status, row.pk)
    return row


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def review(request, business, branch):
    ctx = scope(request.user, request.session, business, branch)
    error = False
    if request.method == "POST":
        pk = request.POST.get("payment", "")
        if not pk.isascii() or not pk.isdigit() or len(pk) > 18:
            raise Http404
        if request.POST.get("decision") == "approve" and request.POST.get("verified") != "on":
            raise PermissionDenied
        try:
            decide(request.user, request.session, business, branch, int(pk), request.POST.get("decision"))
        except (ValidationError, InputError):
            error = True
        else:
            return redirect("pos-wallets", business, branch)
    rows = visible(ctx).select_related("shift__cashier", "document__receipt").order_by("-created", "-pk")
    history = request.GET.get("history") == "1"
    rows = rows.exclude(status="pending") if history else rows.filter(status="pending")
    return render(request, "pos/wallet_requests.html", {
        "ctx": ctx, "history": history, "error": error,
        "can_print": ctx.allows("pos.print"),
        "can_review": ctx.owner and settings.SHOP_WALLETS_ENABLED,
        "page": Paginator(rows, 20).get_page(request.GET.get("page")),
    })
