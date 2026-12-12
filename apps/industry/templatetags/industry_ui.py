from django import template
from apps.subscriptions.policy import policy
from apps.industry.policy import TRACE, enabled

register = template.Library()


@register.simple_tag
def trace_fields(ctx):
    return TRACE in enabled(ctx.business) and policy(ctx.business).permits(TRACE, "write")
