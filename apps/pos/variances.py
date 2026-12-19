"""Secondary review of closed drawers. Approval never changes cash or journals."""
from django import forms
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_safe

from apps.subscriptions.policy import policy
from .models import Shift, VarianceApproval
from .services import audit, scope


class ReviewForm(forms.Form):
    reason = forms.CharField(max_length=500, widget=forms.Textarea, label="Reason and evidence reference")
    confirm = forms.BooleanField(label="I independently verified this drawer difference.")


def differences(ctx):
    return Shift.objects.filter(business=ctx.business, register__warehouse__in=ctx.locations(),
                                closed__isnull=False).exclude(counted=F("expected"))


@transaction.atomic
def approve(user, session, business, branch, pk, reason):
    ctx = scope(user, session, business, branch, write=True, grant="pos.review")
    shift = get_object_or_404(differences(ctx).select_for_update(), pk=pk)
    if shift.cashier_id == user.pk:
        raise PermissionDenied
    reason = reason.strip()
    if not reason or len(reason) > 500:
        raise ValidationError("Record the reason and evidence reference.")
    prior = VarianceApproval.objects.filter(business=ctx.business, shift=shift).first()
    if prior:
        if prior.reviewer_id == user.pk and prior.reason == reason:
            return prior
        raise ValidationError("This variance has already been reviewed.")
    row = VarianceApproval.objects.create(business=ctx.business, shift=shift, reviewer=user, reason=reason)
    audit(ctx, user, "variance_approved", shift.pk)
    return row


@login_required
@require_safe
def queue(request, business, branch):
    ctx = scope(request.user, request.session, business, branch, grant="pos.review")
    history = request.GET.get("status") == "approved"
    rows = differences(ctx).filter(approval__isnull=not history).select_related(
        "register", "cashier", "approval__reviewer").order_by("-closed", "-pk")
    return render(request, "pos/variances.html", {"ctx": ctx, "history": history,
        "rows": Paginator(rows, 25).get_page(request.GET.get("page")),
        "writable": policy(ctx.business).workspace_writable})


@login_required
@require_http_methods(["GET", "POST"])
def review(request, business, branch, pk):
    ctx = scope(request.user, request.session, business, branch, grant="pos.review", write=True)
    row = get_object_or_404(differences(ctx).select_related("register", "cashier"), pk=pk)
    if row.cashier_id == request.user.pk:
        raise PermissionDenied
    form = ReviewForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        try:
            approve(request.user, request.session, business, branch, pk, form.cleaned_data["reason"])
        except ValidationError as exc:
            form.add_error(None, exc)
        else:
            return redirect("pos-variances", business, branch)
    return render(request, "pos/variances.html", {"ctx": ctx, "row": row, "form": form})
