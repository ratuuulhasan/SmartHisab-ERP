from decimal import Decimal
from rest_framework import serializers
from apps.pos.pricing import Cart, currency


class Line(serializers.Serializer):
    variant = serializers.IntegerField(min_value=1)
    qty = serializers.DecimalField(max_digits=18,decimal_places=6)
    disposition = serializers.ChoiceField(choices=["resellable","damaged","scrap"],required=False)
    recoverable = currency(required=False)
    unit_cost = serializers.DecimalField(max_digits=18,decimal_places=6,min_value=0,required=False)


class Replacement(Cart):
    expected = currency(required=False)
    cash = currency(default=Decimal("0.00"))
    bank = currency(default=Decimal("0.00"))


class Proposal(serializers.Serializer):
    tracking = serializers.CharField(max_length=16000, required=False)
    kind = serializers.ChoiceField(choices=["sale_return","exchange","purchase_return","transfer","adjust","count"])
    warehouse = serializers.IntegerField(min_value=1)
    destination = serializers.IntegerField(min_value=1,required=False)
    cutoff_token = serializers.CharField(max_length=1000,required=False)
    source = serializers.IntegerField(min_value=1,required=False)
    loss_kind = serializers.ChoiceField(choices=["damage", "expiry"], required=False)
    reason = serializers.CharField(max_length=300)
    lines = Line(many=True,min_length=1,max_length=100)
    payout = serializers.ChoiceField(choices=["cash","bank","card","credit","bkash","nagad"],required=False)
    replacement = Replacement(required=False)

    def validate(self,data):
        kind = data["kind"]
        is_return = kind in {"sale_return","exchange","purchase_return"}
        for field,needed in [("source",is_return),("destination",kind=="transfer"),("cutoff_token",kind=="count"),
                             ("replacement",kind=="exchange"),("payout",is_return)]:
            if (field in data) != needed:
                raise serializers.ValidationError(f"Check the {field} field for this operation.")
        if data.get("payout") in ("bkash", "nagad"):
            from django.conf import settings
            if not settings.SHOP_WALLETS_ENABLED:
                raise serializers.ValidationError("Wallet refunds are unavailable.")
        if kind=="purchase_return" and data["payout"] not in ("bank","credit"):
            raise serializers.ValidationError("Use bank refund or supplier credit.")
        if "loss_kind" in data and (kind != "adjust" or any(
                row["qty"] >= 0 or "unit_cost" in row for row in data["lines"])):
            raise serializers.ValidationError("For a loss, enter negative quantities and leave unit cost blank.")
        seen = set()
        for row in data["lines"]:
            if row["variant"] in seen:
                raise serializers.ValidationError("Combine repeated variants.")
            seen.add(row["variant"])
            qty = row["qty"]
            if (kind=="count" and qty<0) or (kind=="adjust" and not qty) or (kind not in {"count","adjust"} and qty<=0):
                raise serializers.ValidationError("Invalid quantity for this operation.")
            if kind not in {"count","adjust"} and "unit_cost" in row:
                raise serializers.ValidationError("Valuation is calculated from the ledger.")
            if kind not in {"exchange","sale_return"} and ("disposition" in row or "recoverable" in row):
                raise serializers.ValidationError("Disposition applies to sales returns.")
            if row.get("recoverable") and row.get("disposition")!="damaged":
                raise serializers.ValidationError("Recoverable value is for quarantined goods.")
        data["lines"].sort(key=lambda row:row["variant"])
        return data
