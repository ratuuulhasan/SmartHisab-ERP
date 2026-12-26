from decimal import Decimal
from django import forms
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db.models import OuterRef, Prefetch
from apps.subscriptions.policy import policy
from apps.onboarding.links import destination, linked_setup
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from . import imports, services
from .forms import ConversionForm
from .presentation import label, present
from .labels import label_image
from .models import Product, ProductImage, PriceRule, Unit, Variant
from .selectors import Filters, products, selling_price, variants


def flags(ctx, plan=None):
    plan = plan or policy(ctx.business)
    write = plan.permits("catalogue", "write")
    return {"can_edit": write and ctx.allows("product.edit"), "can_price": write and ctx.allows("product.price"),
            "can_labels": plan.permits("catalogue", "export") and ctx.allows("product.label"),
            "can_import": write and ctx.allows("product.import"),
            "can_cost": ctx.allows("product.cost")}


@login_required
def listing(request, business_id):
    ctx = services.context(request.user, request.session, business_id)
    form = Filters(request.GET, ctx)
    rows = Product.objects.none()
    if form.is_valid():
        f = form.cleaned_data
        choices = variants(ctx, f["group"], f["quantity"] or Decimal(1))
        image_ids = ProductImage.objects.filter(business=ctx.business, product_id=OuterRef("pk")).order_by("pk")
        rows = products(ctx, f).annotate(cover=image_ids.values("pk")[:1]).prefetch_related(Prefetch("variants", queryset=choices, to_attr="items"))
    page = Paginator(rows, 25).get_page(request.GET.get("page"))
    for product in page:
        for item in product.items:
            item.display_price = selling_price(item)
    params = request.GET.copy()
    params.pop("page", None)
    from .stock import can_read_stock
    plan = policy(ctx.business)
    stock_links = can_read_stock(ctx, plan) and ctx.locations().exists()
    return render(request, "catalogue/list.html", {"ctx":ctx, "filter":present(form), "page":page, "stock_links":stock_links,
                  "query":params.urlencode(), **flags(ctx, plan)})


@login_required
def detail(request, business_id, pk):
    ctx = services.context(request.user, request.session, business_id)
    product = services.fetch(Product, ctx, pk)
    items = list(variants(ctx).filter(product=product))
    for item in items:
        item.display_price = selling_price(item)
    rules = PriceRule.objects.filter(business=ctx.business, variant__product=product).select_related("variant","group","branch")
    from django.db.models import Q
    rules = rules.filter(Q(branch__isnull=True) | Q(branch=ctx.branch)).order_by("variant__sku","starts")
    from .stock import matrix
    plan = policy(ctx.business)
    stock = matrix(ctx, product, items, plan, request.GET.get("warehouse"))
    return render(request, "catalogue/detail.html", {"ctx":ctx, "product":product, "items":items, "rules":rules, "stock":stock,
        "setup_return": linked_setup(request, ctx, 9, 10),
        "parts":product.components.select_related("variant"), "images":product.images.filter(business=ctx.business).defer("jpeg"), **flags(ctx, plan)})


@login_required
def setup(request, business_id):
    ctx = services.context(request.user, request.session, business_id)
    tables = [(key, model.objects.filter(business=ctx.business).order_by("name","pk"))
              for key, model in services.MASTERS.items()]
    converter = ConversionForm(request.GET if "quantity" in request.GET else None, ctx=ctx)
    converted = None
    if converter.is_valid():
        values = converter.cleaned_data
        try:
            converted = values["source"].convert(values["quantity"], values["target"])
        except ValidationError as exc:
            converter.add_error("target", " ".join(exc.messages))
    return render(request, "catalogue/setup.html", {"ctx":ctx, "tables":tables, "converter":present(converter),
                  "converted":converted, **flags(ctx)})


def initial(ctx, action, target):
    if action == "edit":
        p = services.fetch(Product, ctx, target)
        return {"name":p.name, "active":p.active, "category":p.category_id, "brand":p.brand_id}
    if action in ("variant","image"):
        services.fetch(Product, ctx, target)
    if action == "components":
        p = get_object_or_404(Product, pk=target, business=ctx.business, kind="combo")
        return {"components":"\n".join(f"{c.variant.sku},{c.quantity}" for c in p.components.select_related("variant"))}
    if action == "remove-image":
        services.fetch(ProductImage, ctx, target)
    if action in ("edit-variant","price"):
        v = services.fetch(Variant, ctx, target)
        if action == "edit-variant":
            return {"sku":v.sku, "barcode":v.barcode, "retail":v.retail, "minimum":v.minimum, "cost":v.cost,
                    "options":v.selections.values_list("option_id", flat=True)}
    if action == "edit-price":
        r = services.fetch(PriceRule, ctx, target)
        services.check_price_scope(ctx, r)
        return {"scope":"branch" if r.branch_id else "global", "group":r.group_id, "amount":r.amount,
                "min_quantity":r.min_quantity, "starts":r.starts, "ends":r.ends}
    return {}


@login_required
@require_http_methods(["GET","POST"])
def editor(request, business_id, action, target=None):
    if action not in {*services.MASTERS, "create","edit","variant","edit-variant","price","edit-price","image","components","remove-image"}:
        raise Http404
    needs_target = action in ("edit","variant","edit-variant","price","edit-price","image","components","remove-image")
    if needs_target != bool(target):
        raise Http404
    ctx = services.context(request.user, request.session, business_id, services.action_grant(action), "write")
    guided = linked_setup(request, ctx, 9, 10) if action == "create" else None
    if request.method == "GET":
        form = services.form_for(ctx, action, initial=initial(ctx, action, target))
    else:
        form, row = services.change(request.user, request.session, business_id, request.POST.get("branch_id"),
                                    action, request.POST, request.FILES, target)
        if row is not None:
            if action in services.MASTERS:
                return redirect("catalogue-setup", business_id)
            product_id = row.pk if isinstance(row, Product) else row.variant.product_id if isinstance(row, PriceRule) else row.product_id
            return redirect(destination("catalogue-detail", [business_id, product_id], guided))
    titles = {"create":"Create product and first variant", "edit":"Edit product", "variant":"Add variant",
              "edit-variant":"Edit variant", "price":"Add price rule", "edit-price":"Edit price rule", "image":"Add product image",
              "components":"Edit combo components","remove-image":"Remove product image"}
    return render(request, "catalogue/form.html", {"ctx":ctx, "setup_return":guided, "form":present(form), "action":action, "title":label(titles.get(action, "Add "+action))})


@login_required
@never_cache
def image(request, business_id, pk):
    ctx = services.context(request.user, request.session, business_id)
    row = services.fetch(ProductImage, ctx, pk)
    data = bytes(row.jpeg)
    if request.GET.get("size") == "pos":
        from io import BytesIO
        from PIL import Image
        with Image.open(BytesIO(data), formats=["JPEG"]) as photo:
            photo.thumbnail((240, 180))
            output = BytesIO()
            photo.save(output, "JPEG", quality=82)
            data = output.getvalue()
    response = HttpResponse(data, content_type="image/jpeg")
    response["X-Content-Type-Options"] = "nosniff"
    return response


class LabelForm(forms.Form):
    variants = forms.ModelMultipleChoiceField(queryset=Variant.objects.none())
    style = forms.ChoiceField(choices=[("barcode","Code 128"),("qr","QR code")])
    layout = forms.ChoiceField(choices=[("a4","A4 sheet"),("thermal","Thermal label (58 mm roll)")])
    copies = forms.IntegerField(min_value=1, max_value=50, initial=1)


@login_required
@never_cache
def labels(request, business_id):
    ctx = services.context(request.user, request.session, business_id, "product.label", "export")
    form = LabelForm(request.POST if request.method == "POST" else None)
    form.fields["variants"].queryset = Variant.objects.filter(business=ctx.business, product__active=True).select_related("product").order_by("sku")
    if request.method == "GET" and request.GET.get("sku"):
        form.initial["variants"] = list(form.fields["variants"].queryset.filter(sku=request.GET["sku"]).values_list("pk", flat=True))
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        if len(data["variants"])*data["copies"] > 200:
            form.add_error(None, "Print at most 200 labels per batch.")
        else:
            printed = []
            for v in data["variants"]:
                printed.extend([{"name":v.product.name, "sku":v.sku, "code":v.barcode,
                    "image":label_image(v.barcode, data["style"])}]*data["copies"])
            return render(request, "catalogue/labels.html", {"labels":printed,"layout":data["layout"],"ctx":ctx})
    return render(request, "catalogue/form.html", {"ctx":ctx,"form":present(form),"title":label("Print labels"),"button":label("Preview labels")})


class UploadForm(forms.Form):
    file = forms.FileField(label="Completed CSV or XLSX template")


@login_required
def import_preview(request, business_id):
    ctx = services.context(request.user, request.session, business_id, "product.import", "write")
    form = UploadForm(request.POST if request.method == "POST" else None, request.FILES or None)
    results = None
    batch = None
    if request.method == "POST" and request.POST.get("batch"):
        batch_id = forms.IntegerField(min_value=1,max_value=2**63-1)
        try:
            pk = batch_id.clean(request.POST["batch"])
        except ValidationError as exc:
            raise Http404 from exc
        batch = imports.apply_batch(request.user, request.session, business_id, pk)
        results = batch.errors
        form = UploadForm()
    elif request.method == "POST" and form.is_valid():
        try:
            batch, results = imports.stage(request.user, request.session, business_id, form.cleaned_data["file"])
        except ValidationError as exc:
            form.add_error("file"," ".join(exc.messages))
    history = imports.ProductImport.objects.filter(business=ctx.business,branch=ctx.branch,actor=request.user).order_by("-pk")
    return render(request, "catalogue/import.html", {"ctx":ctx, "form":form, "results":results,"batch":batch,
        "setup_return": linked_setup(request, ctx, 9),
        "history":Paginator(history,20).get_page(request.GET.get("page")), "can_apply":ctx.branch and ctx.allows("product.edit")})


@login_required
def download(request, business_id, fmt):
    services.context(request.user, request.session, business_id, "product.import", "write")
    if fmt not in ("csv","xlsx"):
        raise Http404
    mime = "text/csv; charset=utf-8" if fmt == "csv" else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    response = HttpResponse(imports.template(fmt), content_type=mime)
    response["Content-Disposition"] = f'attachment; filename="products.{fmt}"'
    return response
