from datetime import timedelta
from uuid import uuid4
from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Sum
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.utils import timezone
from apps.catalogue.models import Product
from apps.catalogue.selectors import variants, selling_price
from config.trace import record
from apps.pos.models import Receipt
from apps.pos.services import outstanding
from apps.engagement.models import Delivery
from apps.industry.models import Trace
from apps.subscriptions.policy import MaintenancePaused, maintenance_active, require_access
from apps.tenants.context import resolve
from apps.trading.models import Balance, Contact
from .adapters import Conflict, TemporaryFailure, PROVIDERS, project
from .models import Connection, Job, Mapping, MockObject

OPERATIONS = {"publish": "woo", "customer": "woo", "payment": "payment", "shipment": "courier"}
CONNECTION_TYPES = (*PROVIDERS, "messaging")


def scope(user, session, business, branch, mode="write", *, lock=False):
    ctx = resolve(user, session, lock=lock)
    if ctx.business.pk != business or not ctx.branch or ctx.branch.pk != branch or not ctx.allows("integrations.manage"):
        raise PermissionDenied
    require_access(ctx.business, "integrations", mode)
    return ctx


def branch_scope(user, session, business, branch, mode="write", *, lock=False):
    """Branch-wide feeds, mappings and settlement jobs cannot use partial stock."""
    ctx = scope(user, session, business, branch, mode, lock=lock)
    ctx.require_full_branch()
    return ctx


@transaction.atomic
def connect(ctx, provider):
    ctx = branch_scope(ctx.membership.user, {"business": ctx.business.pk, "branch": ctx.branch.pk},
                       ctx.business.pk, ctx.branch.pk, lock=True)
    if not settings.ENABLE_PROVIDER_SIMULATIONS and provider != "messaging":
        raise Http404
    if provider not in CONNECTION_TYPES:
        raise ValidationError("Unknown provider")
    return Connection.objects.get_or_create(branch=ctx.branch, provider=provider,
                                           defaults={"operator": ctx.membership.user})[0]


def enqueue(connection, actor, key, operation, payload):
    if not settings.ENABLE_PROVIDER_SIMULATIONS:
        raise Http404
    job, created = Job.objects.get_or_create(connection=connection, key=key,
        defaults={"actor": actor, "operation": operation, "payload": payload})
    if not created and (job.operation != operation or job.payload != payload):
        raise Conflict("Key already used for another request")
    return job


def receipt_for(ctx, pk):
    return get_object_or_404(Receipt.objects.select_related("document"), pk=pk, business=ctx.business,
                             document__branch=ctx.branch, document__warehouse__in=ctx.locations(), document__business=ctx.business)


@transaction.atomic
def submit(ctx, op, target, key, remote=""):
    ctx = branch_scope(ctx.membership.user, {"business": ctx.business.pk, "branch": ctx.branch.pk},
                       ctx.business.pk, ctx.branch.pk, lock=True)
    connection = get_object_or_404(Connection, branch=ctx.branch, provider=OPERATIONS[op], enabled=True)
    payload = {"id": target}
    if op == "publish":
        get_object_or_404(Product, pk=target, business=ctx.business)
    elif op == "customer":
        get_object_or_404(Contact, pk=target, business=ctx.business, customer=True)
        if not remote.isascii() or not remote.isdecimal() or not 0 < int(remote) < 2**63:
            raise ValidationError("A positive WooCommerce customer ID is required")
        payload["remote"] = str(int(remote))
    else:
        receipt_for(ctx, target)
    return enqueue(connection, ctx.membership.user, str(key), op, payload)


@transaction.atomic
def reconcile_message(ctx, target, reference, accepted):
    ctx = scope(ctx.membership.user, {"business": ctx.business.pk, "branch": ctx.branch.pk},
                ctx.business.pk, ctx.branch.pk, lock=True)
    require_access(ctx.business, "messaging", "write")
    if not ctx.allows("messaging.send"):
        raise PermissionDenied
    c = get_object_or_404(Connection.objects.select_for_update(), branch=ctx.branch, provider="messaging", enabled=True)
    delivery = get_object_or_404(Delivery.objects.select_for_update(), pk=target, branch=ctx.branch, business=ctx.business)
    if not reference or len(reference) > 64:
        raise ValidationError("Enter the operator evidence reference")
    kind = delivery.template.channel
    state = "sent" if accepted else "failed"
    snapshot = {"state": state, "operator": ctx.membership.user_id}
    row = Mapping.objects.filter(connection=c, kind=kind, local=str(target)).first()
    if row and row.remote == reference and row.snapshot["state"] == state:
        return
    if row or delivery.state != "uncertain" or Mapping.objects.filter(connection=c, kind=kind, remote=reference).exists():
        raise Conflict("Review requires one uncertain message and a unique evidence reference")
    Mapping.objects.create(connection=c, kind=kind, local=str(target), remote=reference, snapshot=snapshot)
    delivery.state = state
    delivery.save(update_fields=["state"])


def publish(ctx, connection, target):
    ctx = scope(ctx.membership.user, {"business": ctx.business.pk, "branch": ctx.branch.pk},
                ctx.business.pk, ctx.branch.pk)
    ctx.require_full_branch()
    connection = get_object_or_404(Connection, pk=connection.pk, branch=ctx.branch, provider="woo", enabled=True)
    product = get_object_or_404(Product, business=ctx.business, pk=target)
    rows = list(variants(ctx).filter(product=product))
    if not rows or product.kind == "combo":
        raise Conflict("Product requires a supported fulfilment mapping")
    if product.kind != "variable" and len(rows) != 1:
        raise Conflict("Simple and service products require exactly one variant")
    data = {"name": product.name, "status": "publish" if product.active else "draft",
            "type": "variable" if product.kind == "variable" else "simple"}
    children = []
    attributes = {}
    balances = Balance.objects.filter(business=ctx.business, warehouse__branch=ctx.branch, variant__product=product)
    available = dict(balances.values_list("variant_id").annotate(total=Sum("qty")))
    expired = Trace.objects.filter(document__branch=ctx.branch, identity__variant__product=product,
                                   identity__expiry__lt=timezone.localdate())
    for variant_id, amount in expired.values_list("identity__variant_id").annotate(total=Sum("delta")):
        available[variant_id] = available.get(variant_id, 0) - amount
    for variant in rows:
        qty = available.get(variant.pk, 0)
        if int(qty) != qty:
            raise Conflict("WooCommerce stock requires whole units")
        item = {"sku": variant.sku, "regular_price": str(selling_price(variant)),
                "virtual": product.kind == "service", "manage_stock": product.kind != "service"}
        if item["manage_stock"]:
            item["stock_quantity"] = max(0, int(qty))
        options = []
        for selection in variant.attributes:
            name, value = selection.option.attribute.name, selection.option.name
            attributes.setdefault(name, set()).add(value)
            options.append({"name": name, "option": value})
        if data["type"] == "variable":
            children.append((variant.pk, dict(item, attributes=options)))
        else:
            data.update(item)
    if attributes and children:
        data["attributes"] = [{"name": n, "options": sorted(values), "variation": True}
                              for n, values in sorted(attributes.items())]
    parent = project(connection, "product", product.pk, data)
    for pk, item in children:
        project(connection, "variation", pk, dict(item, parent_id=parent))


def queue_refresh():
    if not settings.ENABLE_PROVIDER_SIMULATIONS or maintenance_active():
        return
    """A cron tick refreshes previously published products once per five-minute interval."""
    slot = int(timezone.now().timestamp()) // 300
    rows = Mapping.objects.filter(kind="product", connection__provider="woo", connection__enabled=True)
    for row in rows.select_related("connection__operator").iterator():
        c = row.connection
        if Job.objects.filter(connection=c, operation="publish", payload={"id": int(row.local)},
                              state__in=["pending", "running", "review", "blocked"]).exists():
            continue
        enqueue(c, c.operator, f"refresh:{slot}:{row.local}", "publish", {"id": int(row.local)})


def import_order(connection, data):
    lines = []
    for line in data["line_items"]:
        variation = line["variation_id"]
        mapped = Mapping.objects.filter(connection=connection, remote=str(variation or line["product_id"]),
                                        kind="variation" if variation else "product").first()
        if not mapped or (variation and mapped.snapshot.get("parent_id") != str(line["product_id"])):
            raise Conflict("Unmapped order item")
        if not variation and mapped.snapshot.get("type") == "variable":
            raise Conflict("Variable product requires a mapped variation")
        lines.append(dict(line, local=mapped.local, kind=mapped.kind))
    customer = None
    if data["customer_id"]:
        customer = Mapping.objects.filter(connection=connection, kind="customer", remote=str(data["customer_id"])).first()
        if not customer:
            raise Conflict("Customer mapping required")
    value = dict(data, line_items=lines, customer=customer.local if customer else None)
    key = str(data["id"])
    with transaction.atomic():
        row, created = Mapping.objects.select_for_update().get_or_create(connection=connection, kind="order",
            remote=key, defaults={"local": key, "snapshot": value})
        if not created and row.snapshot != value:
            if value["date_modified_gmt"] <= row.snapshot["date_modified_gmt"]:
                raise Conflict("Order revision is older or ambiguous")
            row.snapshot = value
            row.save(update_fields=["snapshot"])


def execute(job):
    if not settings.ENABLE_PROVIDER_SIMULATIONS:
        raise Http404
    c = get_object_or_404(Connection.objects.select_related("branch"), pk=job.connection_id, enabled=True)
    p, op = job.payload, job.operation
    ctx = branch_scope(job.actor, {"business": c.branch.business_id, "branch": c.branch_id}, c.branch.business_id, c.branch_id)
    if op != "reconcile" and {"order": "woo", "settlement": "payment", **OPERATIONS}.get(op) != c.provider:
        raise PermissionDenied
    if op == "publish":
        publish(ctx, c, p["id"])
    elif op == "order":
        import_order(c, p)
    elif op == "customer":
        get_object_or_404(Contact, pk=p["id"], business=ctx.business, customer=True)
        existing = Mapping.objects.filter(connection=c, kind="customer")
        if existing.filter(local=str(p["id"])).exclude(remote=p["remote"]).exists() or existing.filter(
                remote=p["remote"]).exclude(local=str(p["id"])).exists():
            raise Conflict("Customer mapping already bound")
        existing.get_or_create(connection=c, kind="customer", local=str(p["id"]), remote=p["remote"])
    elif op == "settlement":
        mapped = Mapping.objects.filter(connection=c, kind="payment", remote=p["reference"]).first()
        if not mapped:
            raise Conflict("Unknown provider payment")
        receipt = receipt_for(ctx, mapped.local)
        expected = mapped.snapshot
        if (expected["amount"] != p["amount"] or expected["currency"] != p["currency"]
                or int(outstanding(receipt)*100) != p["amount"]):
            raise Conflict("Amount, currency or current receivable differs")
        Mapping.objects.get_or_create(connection=c, kind="settlement", local=mapped.local, remote=mapped.remote,
                                      defaults={"snapshot": p})
    elif op == "reconcile":
        for row in Mapping.objects.filter(connection=c, kind__in=("payment", "shipment", "product", "variation")):
            remote = MockObject.objects.filter(connection=c, reference=row.local, kind=row.kind).first()
            if remote and row.kind == "shipment":
                tracking = remote.payload.get("status")
                if (tracking in {"pre_transit", "in_transit", "out_for_delivery", "delivered", "failure", "return_to_sender"}
                        and dict(remote.payload, status=row.snapshot["status"]) == row.snapshot):
                    row.snapshot = remote.payload
                    row.save(update_fields=["snapshot"])
                    continue
            if not remote or remote.payload != row.snapshot:
                raise Conflict("Provider differs for " + row.kind + " " + row.local)
    else:
        receipt = receipt_for(ctx, p["id"])
        if op == "payment":
            due = outstanding(receipt)
            if due <= 0 or receipt.document.currency != "BDT":
                raise Conflict("Expected an outstanding BDT receivable")
            payload = {"amount": int(due*100), "currency": "bdt"}
            previous = Mapping.objects.filter(connection=c, kind=op, local=str(receipt.pk)).first()
            if previous and previous.snapshot != payload:
                raise Conflict("Receivable changed after payment request")
            project(c, op, receipt.pk, payload)
        elif op == "shipment":
            if not Mapping.objects.filter(connection=c, kind=op, local=str(receipt.pk)).exists():
                project(c, op, receipt.pk, {"reference": receipt.number, "mode": "test",
                                           "tracking_code": f"MOCK-{c.pk}-{receipt.pk}", "status": "pre_transit"})
        else:
            raise Conflict("Unknown operation")


def run_one():
    if not settings.ENABLE_PROVIDER_SIMULATIONS or maintenance_active():
        return False
    now = timezone.now()
    with transaction.atomic():
        # Lock one connection and retain FIFO order even during a retry delay.
        from django.db.models import Exists, OuterRef, Subquery
        waiting = Job.objects.filter(connection=OuterRef("pk"), state__in=["pending", "running"]).order_by("pk")
        c = Connection.objects.select_for_update(skip_locked=True).annotate(
            waiting=Exists(waiting), head_ready=Subquery(waiting.values("ready")[:1])
        ).filter(waiting=True, head_ready__lte=now).order_by("head_ready", "pk").first()
        if c is None:
            return False
        job = Job.objects.filter(connection=c, state__in=["pending", "running"]).order_by("pk").first()
        if job is None or job.ready > now:
            return False
        if job.state == "running":
            job.state, job.detail = "review", "Lease expired; reconcile before replay"
            job.save(update_fields=["state", "detail"])
            return True
        previous_ready = job.ready
        job.attempts += 1
        job.state, job.lease, job.ready = "running", uuid4(), now + timedelta(minutes=10)
        job.save()
    state, detail = "done", ""
    try:
        execute(job)
    except MaintenancePaused:
        # Restore the same FIFO head when authorization paused before provider work.
        if Job.objects.filter(pk=job.pk, lease=job.lease, state="running").update(
                state="pending", ready=previous_ready, lease=None, attempts=job.attempts - 1):
            record("integrations", "pending", job.pk, actor=job.actor_id)
        return False
    except TemporaryFailure:
        state = "pending" if job.attempts < 5 else "review"
        detail = "Temporary provider failure"
    except (PermissionDenied, Http404):
        state, detail = "blocked", "Scope, entitlement or object unavailable"
    except Conflict as exc:
        state, detail = "review", str(exc)
    if Job.objects.filter(pk=job.pk, lease=job.lease, state="running").update(
            state=state, detail=detail, ready=now+timedelta(seconds=2**min(job.attempts, 5)), lease=None):
        record("integrations", state, job.pk, actor=job.actor_id)
    return True
