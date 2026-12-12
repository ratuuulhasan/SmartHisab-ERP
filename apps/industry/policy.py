from django.core.exceptions import PermissionDenied
from apps.subscriptions.policy import policy, require_access
from .models import Settings

TRACE, SERVICE, DINING = "trace_stock", "service_desk", "restaurant"
SECTORS = {
    "general": (), "grocery": (TRACE,), "cosmetics": (TRACE,), "pharmacy": (TRACE,),
    "electronics": (TRACE, SERVICE), "mobile": (TRACE, SERVICE), "restaurant": (TRACE, DINING),
    "mixed": (TRACE, SERVICE, DINING),
}
GRANTS = {TRACE: "industry.trace", SERVICE: "industry.service", DINING: "industry.dining"}


def enabled(business):
    profile = Settings.objects.filter(business=business).first()
    return set(profile.modules).intersection(SECTORS.get(profile.sector, ())) if profile else set()


def access(ctx, feature, mode="read", grant=None):
    if feature not in enabled(ctx.business) or not ctx.allows(grant or GRANTS[feature]):
        raise PermissionDenied
    require_access(ctx.business, feature, mode)


def visible(ctx):
    terms = policy(ctx.business)
    return {f for f in enabled(ctx.business) if ctx.allows(GRANTS[f]) and terms.permits(f)}


def can_setup(ctx):
    return ctx.allows("industry.setup") and any(policy(ctx.business).permits(f) for f in GRANTS)
