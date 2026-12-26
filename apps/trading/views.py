import uuid
from itertools import zip_longest

from django import forms
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.catalogue.models import PriceGroup, Variant
from apps.subscriptions.policy import policy
from apps.onboarding.links import destination, linked_setup
from django.core.exceptions import PermissionDenied
from config.api_errors import error_response
from apps.tenants.models import AccessEvent
from . import services
from .purchases import history, permissions
from .people import directory, statement
from .models import Balance, Contact, Document, Movement


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ["name","customer","supplier","supplier_group","credit_limit","price_group"]

    def __init__(self, ctx, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.is_bound and "supplier_group" not in self.data:
            self.fields.pop("supplier_group")
        allowed = ctx.owner and policy(ctx.business).permits("catalogue", "write")
        if self.is_bound and "price_group" in self.data and not allowed:
            raise PermissionDenied
        if not allowed or (self.is_bound and "price_group" not in self.data):
            self.fields.pop("price_group")
        else:
            self.fields["price_group"].queryset = PriceGroup.objects.filter(business=ctx.business).order_by("name")

    def clean(self):
        data = super().clean()
        if data.get("supplier_group") and not data.get("supplier"):
            self.add_error("supplier_group", "Choose supplier before setting a supplier group.")
        if data.get("price_group") and not data.get("customer"):
            self.add_error("price_group", "Only customers can receive group pricing.")
        return data


@transaction.atomic
def save_contact(request, business, branch, pk):
    ctx = services.scope(request.user, request.session, business, branch, "contact.edit", write=True)
    row = get_object_or_404(Contact, business=ctx.business, pk=pk) if pk else Contact(business=ctx.business)
    old_roles = row.customer, row.supplier
    previous_group = row.price_group_id
    form = ContactForm(ctx, request.POST, instance=row)
    if form.is_valid():
        if pk and ((old_roles[0] and not row.customer) or (old_roles[1] and not row.supplier)):
            form.add_error(None, "Existing contact roles must be retained.")
        elif not row.customer and row.credit_limit:
            form.add_error("credit_limit", "Only customers can receive credit.")
        elif pk and services.credit_available(row) < 0:
            form.add_error("credit_limit", "Limit is below current receivables.")
        elif Contact.objects.filter(business=ctx.business, name=row.name).exclude(pk=pk).exists():
            form.add_error("name", "This contact already exists.")
        else:
            form.save()
            if previous_group != row.price_group_id:
                AccessEvent.objects.create(business=ctx.business, actor=request.user,
                                           action="contact.pricing", target_id=row.pk)
            AccessEvent.objects.create(business=ctx.business, actor=request.user, action="contact.save", target_id=row.pk)
            return form, True
    return form, False


@login_required
@require_http_methods(["GET","POST"])
def contact(request, business, branch, pk=None):
    ctx = services.scope(request.user, request.session, business, branch, "contact.edit")
    if request.method == "POST":
        form, saved = save_contact(request, business, branch, pk)
        if saved:
            if request.GET.get("people") == "1":
                return redirect("trade-ledger", business, branch, form.instance.pk)
            return redirect("trade", business, branch)
    else:
        form = ContactForm(ctx, instance=get_object_or_404(Contact, business=ctx.business, pk=pk) if pk else None)
        if not pk and request.GET.get("supplier") == "1":
            form.initial.update(supplier=True, customer=False)
        elif not pk and request.GET.get("customer") == "1":
            form.initial.update(customer=True, supplier=False)
    return render(request, "trading/contact.html", {"form": form,"ctx":ctx})


def branch_documents(ctx):
    # Purchasing can read allocations against its open items; general accounting vouchers use books permissions.
    return ctx.documents(Document.objects.all()).exclude(memo__isnull=False,contact__isnull=True)


@login_required
def workspace(request, business, branch):
    ctx = services.scope(request.user, request.session, business, branch)
    if "stock" in request.GET:
        from .inventory import stock_context
        return render(request, "trading/inventory.html", {**stock_context(request, ctx),
            "setup_return": linked_setup(request, ctx, 10)})
    docs = branch_documents(ctx)
    if request.GET.get("people") == "1":
        return render(request, "trading/people.html", directory(request, ctx, docs))
    if request.GET.get("purchases") == "1":
        return render(request, "trading/purchases.html", history(request, ctx, docs))
    access = permissions(ctx)
    contacts = Contact.objects.filter(business=ctx.business).order_by("name")
    balances = Balance.objects.filter(business=ctx.business, warehouse__in=ctx.locations()).select_related("warehouse","variant")
    return render(request, "trading/workspace.html", {"ctx":ctx, "contacts":contacts, "balances": balances,
                  "docs":docs.select_related("contact").order_by("-pk"), "edit":access["can_edit"],
                  "actions":[(op,services.LABELS[op]) for op in access["actions_allowed"]]})


@login_required
def ledger(request, business, branch, pk):
    ctx = services.scope(request.user, request.session, business, branch)
    party = get_object_or_404(Contact, business=ctx.business, pk=pk)
    data = statement(request, ctx, party, branch_documents(ctx))
    data["customer_history"] = (party.customer and ctx.allows("crm.manage")
                                and policy(ctx.business).permits("crm", "read"))
    credit = {}
    if ctx.owner and policy(ctx.business).permits("corrections"):
        if party.customer:
            credit["store"] = -services.contact_debit_balance(party,"Store credit")
        if party.supplier:
            credit["supplier"] = services.contact_debit_balance(party,"Supplier credit")
    return render(request, "trading/ledger.html", {"party": party, "credit": credit, **data})


@login_required
def stock_card(request, business, branch, pk):
    ctx = services.scope(request.user, request.session, business, branch)
    balance = get_object_or_404(Balance, business=ctx.business, warehouse__in=ctx.locations(), pk=pk)
    rows = Movement.objects.filter(business=ctx.business, warehouse=balance.warehouse, variant=balance.variant)
    return render(request, "trading/stock.html", {"ctx":ctx, "balance":balance,
                  "rows":rows.select_related("document").order_by("document__date","pk")})


@login_required
def detail(request, business, branch, pk):
    ctx = services.scope(request.user, request.session, business, branch)
    doc = get_object_or_404(branch_documents(ctx), pk=pk)
    due = None
    if doc.operation in {"receive","opening_ap"}:
        due = services.account_due(doc)
    order_rows = remaining_lines(doc)
    return render(request, "trading/detail.html", {"ctx":ctx,"doc":doc,"due":due,
                  "setup_return": linked_setup(request, ctx, 10) if doc.operation == "opening" else None,"order_rows":order_rows,
                  "voided":doc.followups.filter(operation="reverse").exists(),
                  "can_receive":any(qty > 0 for _, qty in order_rows), **permissions(ctx)})


def remaining_lines(doc):
    received = Movement.objects.filter(business=doc.business_id, document__source=doc).exclude(
        document__followups__operation="reverse")
    totals = dict(received.values_list("variant_id").annotate(v=Sum("qty")))
    return [(line, line.qty - totals.get(line.variant_id, 0))
            for line in doc.order_lines.select_related("variant")]


def choices(ctx, operation):
    docs = branch_documents(ctx).exclude(followups__operation="reverse")
    kinds = {"receive":["order"], "payment":["receive","opening_ap"],
             "reverse":["receive","payment","opening","opening_ar","opening_ap"]}
    return {"contacts":Contact.objects.filter(business=ctx.business, **({"customer":True} if operation=="opening_ar" else {"supplier":True})),
            "warehouses":ctx.locations(),
            "sources":docs.filter(operation__in=kinds.get(operation, [])).select_related("contact", "warehouse").order_by("-pk"),
            "variants":Variant.objects.filter(business=ctx.business, product__active=True, product__kind__in=["simple","variable"]).select_related("product__unit")}


@login_required
@require_http_methods(["GET","POST"])
def editor(request, business, branch, operation):
    if operation not in services.GRANTS:
        from django.http import Http404
        raise Http404
    ctx = services.scope(request.user, request.session, business, branch, services.GRANTS[operation])
    guided = None
    if operation == "opening" and "setup" in request.GET:
        guided = linked_setup(request, ctx, 10)
        if not guided or (request.method == "POST" and
                          request.POST.get("warehouse") != str(guided.warehouse_id)):
            raise PermissionDenied
    fields = services.FIELDS[operation]
    error = None
    key = request.POST.get("key") or uuid.uuid4()
    if request.method == "POST":
        data = {k: request.POST.get(k) for k in (fields | {"key","date"}) - {"lines"}}
        if request.POST.get("tracking"):
            data["tracking"] = request.POST["tracking"]
        if operation == "receive":
            data["landed"] = request.POST.get("landed") or "0"
            data["vat_rate"] = request.POST.get("vat_rate") or "0"
        if "lines" in fields:
            columns = ["variant","qty"] if operation == "receive" else ["variant","qty","unit_cost"]
            if operation == "receive":
                columns += [k for k in ("discount", "discount_percent") if k in request.POST]
            rows = zip(*(request.POST.getlist(c) for c in columns), strict=True)
            try:
                data["lines"] = [
                    {key: value for key, value in zip(columns, row) if value or key in ("variant", "qty", "unit_cost")}
                    for row in rows if any(row)
                ]
            except ValueError:
                error = "Each line needs matching fields."
        if not error:
            try:
                doc = services.post(request.user, request.session, business, branch, operation, data)
                return redirect(destination("trade-doc", [business, branch, doc.pk], guided))
            except (ValidationError, serializers.ValidationError) as exc:
                error = getattr(exc, "detail", None) or exc.messages
    options = choices(ctx, operation)
    if guided:
        options["warehouses"] = [guided.warehouse]
    source_id = request.GET.get("source")
    if operation in ("receive", "payment") and source_id:
        if not source_id.isascii() or not source_id.isdigit() or len(source_id) > 19 or int(source_id) >= 2**63:
            from django.http import Http404
            raise Http404
        source = get_object_or_404(options["sources"], pk=source_id)
        options["sources"] = [source]
        if operation == "receive":
            remaining = {line.variant_id: qty for line, qty in remaining_lines(source) if qty > 0}
            options["variants"] = options["variants"].filter(pk__in=remaining)
        else:
            options["balance"] = services.account_due(source)
    entered = list(zip_longest(*(request.POST.getlist(k)[:100] for k in ("variant", "qty", "unit_cost", "discount", "discount_percent")), fillvalue=""))
    return render(request, "trading/post.html", {"ctx":ctx, "op":operation,"label":services.LABELS[operation],"fields":fields,"key":key,
                  "today":timezone.localdate().isoformat(), "error":error, "setup_return":guided,
                  "entered":entered or [("", "", "", "", "")], **permissions(ctx), **options})


@api_view(["POST"])
def action(request, business, branch, operation):
    if operation not in services.GRANTS:
        return Response({"detail":"Unknown operation."},status=404)
    try:
        doc = services.post(request.user, request.session, business, branch, operation, request.data)
    except services.KeyConflict as exc:
        return error_response("idempotency_conflict", exc.messages[0], 409)
    except ValidationError as exc:
        raise serializers.ValidationError(exc.messages) from exc
    return Response({"id":doc.pk, "operation":doc.operation, "total":format(doc.total,".2f"), "currency":doc.currency,
                     "movements":list(doc.movements.order_by("pk").values_list("pk",flat=True)),
                     "journal":list(doc.journal.order_by("pk").values_list("pk",flat=True))})
