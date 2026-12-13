from django.core.exceptions import ValidationError as DomainError
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .billing import issue, owner
from .policy import policy
from .models import Coverage
from django.utils import timezone
from django.views.decorators.cache import never_cache


class Renewal(serializers.Serializer):
    business_id = serializers.IntegerField(min_value=1)
    price_id = serializers.IntegerField(min_value=1)
    key = serializers.UUIDField()
    coupon = serializers.CharField(max_length=50, required=False, allow_blank=True)


@never_cache
@api_view(["GET"])
def current(request):
    business = owner(request.user, request.session.get("business"))
    terms = policy(business)
    edition = terms.term.edition if terms.term else None
    following = Coverage.objects.filter(business=business, starts__gt=timezone.now()).order_by("starts", "pk")
    return Response({"business_id": business.pk, "state": terms.state,
                     "package": str(edition) if edition else None,
                     "features": [f for f in edition.features if terms.permits(f)] if edition else [],
                     "limits": edition.limits if edition else {},
                     "write": terms.workspace_writable, "grace_until": terms.next_check if terms.state == "grace" else None,
                     "scheduled": list(following.values("edition_id", "starts", "ends")),
                     "edition_id": terms.term.edition_id if terms.term else None,
                     "ends": terms.term.ends if terms.term else None, "export": terms.permits(mode="export")})


@api_view(["POST"])
def renew(request):
    form = Renewal(data=request.data)
    form.is_valid(raise_exception=True)
    v = form.validated_data
    if v["business_id"] != request.session.get("business"):
        raise serializers.ValidationError({"business_id": "Select this business first."})
    try:
        invoice = issue(request.user, v["business_id"], v["price_id"], v["key"], v.get("coupon", ""))
    except DomainError as exc:
        raise serializers.ValidationError(exc.messages) from exc
    return Response({"invoice_id": invoice.pk, "status": invoice.status, "total": str(invoice.total),
                     "currency": invoice.currency, "discount": str(invoice.discount),
                     "setup_fee": str(invoice.setup_fee), "subtotal": str(invoice.subtotal)})
