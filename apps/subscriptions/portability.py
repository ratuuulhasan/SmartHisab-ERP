"""Owner export. Explicit column projection keeps new secret fields private by default."""
import base64
import hashlib
import json

from django.apps import apps
from django.core.serializers.json import DjangoJSONEncoder
from django.db.models import Case, F, Value, When

from apps.accounting.exports import buffered_response


SCOPES = {
    "industry.Employee": "branch__business_id",
    "industry.Workday": "employee__branch__business_id",
    "industry.SalesTarget": "employee__branch__business_id",
    "industry.Payroll": "employee__branch__business_id",
    "industry.Recipe": "branch__business_id",
    "industry.ProductionRun": "recipe__branch__business_id",
    "tenants.Business": "pk",
    "subscriptions.Payment": "invoice__business_id",
    "subscriptions.ConfirmedRefund": "payment__invoice__business_id",
    "subscriptions.Reply": "ticket__business_id",
    "industry.Tracking": "variant__business_id",
    "industry.Trace": "identity__business_id",
    "industry.ServiceCase": "branch__business_id",
    "industry.CaseEvent": "case__branch__business_id",
    "industry.DiningTable": "branch__business_id",
    "industry.Ticket": "table__branch__business_id",
    "industry.TicketLine": "ticket__table__branch__business_id",
    "industry.CommandLog": "branch__business_id",
    "integrations.Connection": "branch__business_id",
    "integrations.Mapping": "connection__branch__business_id",
    "integrations.Job": "connection__branch__business_id"
}

FIELDS = {
    "industry.Employee": "id branch_id member_id title",
    "industry.Workday": "id employee_id day status",
    "industry.SalesTarget": "id employee_id month target",
    "industry.Payroll": "id employee_id month salary allowance withheld tender maker_id first_id second_id rejected_by_id payment_id",
    "industry.Recipe": "id branch_id name output_id materials",
    "industry.ProductionRun": "id recipe_id document_id units",
    "tenants.Business": "id name active owner_id",
    "tenants.Branch": "id business_id name",
    "tenants.Warehouse": "id business_id name branch_id",
    "tenants.Role": "id business_id name grants",
    "tenants.Membership": "id business_id user_id role_id active",
    "tenants.BranchAccess": "id business_id membership_id branch_id",
    "tenants.WarehouseAccess": "id business_id assignment_id warehouse_id branch_id",
    "tenants.AccessEvent": "id business_id actor_id action target_id occurred_at",
    "subscriptions.Account": "business_id cancelled state next_check renewal_price_id renewal_lead_days invoice_due",
    "subscriptions.Coverage": "id business_id edition_id kind starts ends",
    "subscriptions.Invoice": "id billing_address change_kind setup_fee billed_to plan_label business_id price_id coupon_code subtotal discount total currency status created coverage_id",
    "subscriptions.Payment": "id method invoice_id reference amount currency status submitted_by_id reviewed_by_id reviewed_at",
    "subscriptions.MeterEvent": "id business_id coverage_id resource delta",
    "subscriptions.BillingProfile": "business_id name address email_reminders reminder_days",
    "subscriptions.ConfirmedRefund": "id payment_id reference amount recorded_by_id recorded",
    "subscriptions.Ticket": "id category priority business_id subject closed",
    "subscriptions.Reply": "id attachment from_platform ticket_id author_id body created",
    "catalogue.Category": "id business_id name",
    "catalogue.ProductImport": "id business_id actor_id branch_id created applied state count",
    "catalogue.Brand": "id business_id name",
    "catalogue.PriceGroup": "id business_id name",
    "catalogue.Unit": "id business_id name dimension root_id factor",
    "catalogue.Attribute": "id business_id name",
    "catalogue.Option": "id business_id attribute_id name",
    "catalogue.Product": "id business_id name kind category_id brand_id unit_id active",
    "catalogue.Variant": "id business_id product_id sku barcode combination retail cost minimum",
    "catalogue.Selection": "id business_id variant_id option_id",
    "catalogue.Component": "id business_id product_id variant_id quantity",
    "catalogue.ProductImage": "id business_id product_id jpeg alt",
    "catalogue.PriceRule": "id business_id variant_id group_id branch_id min_quantity amount starts ends",
    "trading.Contact": "id business_id name customer supplier supplier_group credit_limit price_group_id",
    "trading.ControlAccount": "id business_id name kind",
    "trading.Document": "id business_id branch_id warehouse_id contact_id source_id actor_id operation date created currency total landed",
    "trading.OrderLine": "id business_id document_id variant_id qty unit_cost",
    "trading.Balance": "id business_id warehouse_id variant_id qty value",
    "trading.Movement": "id business_id document_id warehouse_id variant_id qty value unit_cost freight",
    "trading.JournalTransfer": "id business_id document_id debit_id credit_id amount",
    "trading.PostingEvent": "id business_id document_id created",
    "pos.Register": "id business_id warehouse_id name prefix",
    "pos.Shift": "id business_id register_id cashier_id opened closed opening counted expected",
    "pos.VarianceApproval": "id business_id shift_id reviewer_id reason reviewed",
    "pos.ProductTax": "id business_id product_id rate inclusive",
    "pos.SavedCart": "id business_id branch_id cashier_id kind label payload revision invoice_id created",
    "pos.Receipt": "id business_id document_id shift_id number snapshot cash bank card credit due change",
    "corrections.Request": "id business_id kind state warehouse_id destination_id source_id creator_id reason payload created",
    "corrections.Action": "id business_id request_id actor_id name state document_id created",
    "corrections.ReturnLine": "id business_id document_id source_id variant_id qty net tax disposition snapshot",
    "corrections.Settlement": "id business_id document_id replacement_id shift_id applied_due cash bank card credit exchanged",
    "accounting.WalletEntry": "id business_id document_id provider reference amount fee",
    "accounting.AccountDetail": "id business_id account_id code flow active",
    "accounting.FiscalYear": "id business_id start end closed",
    "accounting.Period": "id business_id year_id start end locked",
    "accounting.Memo": "id business_id document_id reason",
    "accounting.Statement": "id business_id branch_id start end opening closing actor_id",
    "accounting.BankMatch": "id business_id statement_id pair_id reference date value",
    "engagement.CustomerGroup": "id business_id branch_id name",
    "engagement.Profile": "id business_id branch_id contact_id group_id enrolled email phone email_consent sms_consent revision",
    "engagement.ConsentEvent": "id business_id branch_id profile_id actor_id evidence email_consent sms_consent revision created",
    "engagement.Lead": "id business_id branch_id name stage contact_id",
    "engagement.FollowUp": "id business_id branch_id lead_id due note actor_id done",
    "engagement.Promotion": "id business_id branch_id code group_id starts ends percent active",
    "engagement.RewardRule": "id business_id branch_id points_per_hundred point_value",
    "engagement.CommissionRule": "id business_id branch_id member_id percent",
    "engagement.GiftCard": "id business_id branch_id",
    "engagement.Benefit": "id business_id branch_id document_id source_id kind profile_id member_id card_id basis points value",
    "engagement.MessageTemplate": "id business_id branch_id name channel body",
    "engagement.Delivery": "id business_id branch_id actor_id profile_id template_id revision due next_attempt state claimed attempts",
    "engagement.Publication": "id business_id branch_id title active prices",
    "engagement.Listing": "id business_id branch_id variant_id title category visible",
    "integrations.Connection": "id branch_id provider operator_id enabled",
    "integrations.Mapping": "id connection_id kind local remote",
    "integrations.Job": "id connection_id actor_id operation state attempts ready",
    "industry.Settings": "id business_id sector modules",
    "industry.Tracking": "id variant_id mode warranty_days",
    "industry.Identity": "id business_id variant_id code unique_unit expiry",
    "industry.Trace": "id identity_id document_id movement_id delta returned warranty_until",
    "industry.ServiceCase": "id branch_id identity_id sale_id kind state problem",
    "industry.CaseEvent": "id case_id actor_id state note created",
    "industry.DiningTable": "id branch_id name",
    "industry.Ticket": "id table_id state invoice_id created",
    "industry.TicketLine": "id ticket_id variant_id qty modifier",
    "industry.CommandLog": "id branch_id actor_id operation target created",
    "onboarding.Progress": "business_id branch_id warehouse_id template completed skipped version updated rate inclusive",
    "accounting.ExpenseSchedule": "id business_id branch_id category_id label estimate first_due next_due active",
    "accounting.ExpenseDraft": "id business_id schedule_id due document_id rejected decided_at",
    "trading.StockThreshold": "id business_id warehouse_id product_id minimum",
    # Only decision history here. Posted money and references belong to WalletEntry.
    "pos.WalletRequest": "id business_id shift_id operation provider status created decided document_id",
}


def encode(value):
    return json.dumps(value, ensure_ascii=False, cls=DjangoJSONEncoder).encode("utf-8")


def download(business, legacy):
    def write(stream):
        stream.write(encode(legacy)[:-1] + b',"format_version":2,"tables":{')
        for index, (label, fields) in enumerate(FIELDS.items()):
            model = apps.get_model(label)
            rows = model.objects.filter(**{SCOPES.get(label, "business_id"): business.pk})
            if index:
                stream.write(b",")
            stream.write(encode(label) + b":[")
            binary = any(model._meta.get_field(f).get_internal_type() == "BinaryField" for f in fields.split())
            projection = rows.order_by("pk").values(*fields.split())
            if label == "subscriptions.Payment":
                # Match the billing portal. Approval notes and proof are operator-only.
                projection = projection.annotate(owner_reason=Case(
                    When(status="rejected", then=F("reason")), default=Value("")
                ))
            for number, row in enumerate(projection.iterator(chunk_size=1 if binary else 128)):
                if label == "subscriptions.Payment":
                    row["reason"] = row.pop("owner_reason")
                if number:
                    stream.write(b",")
                for key, value in row.items():
                    if isinstance(value, (bytes, memoryview)):
                        row[key] = {"sha256": hashlib.sha256(value).hexdigest(),
                                    "base64": base64.b64encode(value).decode("ascii")}
                stream.write(encode(row))
            stream.write(b"]")
        stream.write(b"}}")

    return buffered_response("application/json", write)
