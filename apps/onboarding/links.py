"""Optional navigation for the current owner's setup, never an authorization grant."""
from django.urls import reverse

from apps.subscriptions.policy import policy
from .models import Progress
from .services import OPTIONAL, eligible


def linked_setup(request, ctx, *steps):
    marker = request.GET.get("setup")
    if not marker or not ctx.owner or not ctx.branch:
        return None
    progress = Progress.objects.filter(
        business=ctx.business, branch=ctx.branch, warehouse__in=ctx.locations()
    ).select_related("warehouse").first()
    if not progress or str(progress.version) != marker or progress.step not in steps:
        return None
    terms = policy(ctx.business)
    feature = "pos" if progress.step == 12 else OPTIONAL[progress.step]
    if eligible(ctx, terms) and terms.permits(feature, "write"):
        return progress
    return None


def destination(name, args, progress):
    return reverse(name, args=args, query={"setup": progress.version} if progress else None)
