from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from apps.pos.models import Register
from apps.catalogue.models import Variant
from apps.tenants.context import switch_branch
from .forms import TITLES, step_form, tr
from .guidance import guide, previews
from .services import OPTIONAL, advance, evidence, needs_switch, scope


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def wizard(request, business):
    error = None
    if request.method == "POST":
        try:
            selected = advance(request.user, request.session, business, request.POST)
        except ValidationError as exc:
            error = " ".join(exc.messages)
        else:
            if selected:
                switch_branch(request, selected)
            return redirect("workspace:setup", business=business)

    ctx, terms, progress = scope(request.user, request.session, business)
    step = progress.step
    switch = needs_switch(ctx, progress)
    allowed = step not in OPTIONAL or terms.permits(OPTIONAL[step], "write")
    form = None
    ready = False
    registers = []
    if not switch and allowed and step <= 12:
        # Keep submitted values only for the same step and branch. Never replay a stale form.
        same_step = (
            error and request.POST.get("action") == "save"
            and request.POST.get("step") == str(step)
            and request.POST.get("version") == str(progress.version)
            and request.POST.get("branch") == str(request.session.get("branch") or "")
        )
        form = step_form(ctx, progress, request.POST if same_step else None)
        if same_step and not form.is_valid():
            error = tr("Check the marked fields and try again.", "চিহ্নিত ঘরগুলো ঠিক করে আবার চেষ্টা করুন।")
        ready = evidence(ctx, progress)
        if step == 6:
            registers = Register.objects.filter(business=ctx.business, warehouse=progress.warehouse)
    has_stock_items = False
    if step == 10 and allowed and not switch:
        has_stock_items = Variant.objects.filter(
            business=ctx.business, product__business=ctx.business, product__active=True,
            product__kind__in=["simple", "variable"]).exists()
    checklist = [
        (index, tr(*title), index in progress.completed, index in progress.skipped,
         step == 13 and index in progress.skipped and terms.permits(OPTIONAL[index], "write"))
        for index, title in enumerate(TITLES, 1)
    ]
    return render(request, "onboarding/wizard.html", {
        "ctx": ctx, "progress": progress, "step": step, "optional": step in OPTIONAL,
        "examples": previews(ctx, terms, form.fields["industry"]) if step == 2 and form is not None else [],
        "guide": guide(progress.template) if progress.template else None,
        "next_title": next((name for n, name, done, skipped, _ in checklist if n > step and not done and not skipped), None),
        "checklist": checklist, "form": form, "error": error, "switch": switch,
        "title": tr(*TITLES[step - 1]) if step <= 12 else tr("Setup summary", "সেটআপের সারাংশ"),
        "reviewed": len(progress.completed) + len(progress.skipped),
        "allowed": allowed, "ready": ready, "has_stock_items": has_stock_items,
        "can_create_product": terms.permits("catalogue", "write") and ctx.allows("product.edit"), "registers": registers,
        "pos": terms.permits("pos", "write"), "bn": request.LANGUAGE_CODE == "bn",
    }, status=400 if error else 200)
