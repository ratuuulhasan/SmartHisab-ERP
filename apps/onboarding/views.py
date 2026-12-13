from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from apps.pos.models import Register
from apps.tenants.context import switch_branch
from .forms import TITLES, step_form, tr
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
        form = step_form(ctx, progress)
        ready = evidence(ctx, progress)
        if step == 6:
            registers = Register.objects.filter(business=ctx.business, warehouse=progress.warehouse)
    checklist = [
        (index, tr(*title), index in progress.completed, index in progress.skipped,
         step == 13 and index in progress.skipped and terms.permits(OPTIONAL[index], "write"))
        for index, title in enumerate(TITLES, 1)
    ]
    return render(request, "onboarding/wizard.html", {
        "ctx": ctx, "progress": progress, "step": step, "optional": step in OPTIONAL,
        "checklist": checklist, "form": form, "error": error, "switch": switch,
        "title": tr(*TITLES[step - 1]) if step <= 12 else tr("Setup summary", "সেটআপের সারাংশ"),
        "reviewed": len(progress.completed) + len(progress.skipped),
        "allowed": allowed, "ready": ready, "registers": registers,
        "pos": terms.permits("pos", "write"), "bn": request.LANGUAGE_CODE == "bn",
    }, status=400 if error else 200)
