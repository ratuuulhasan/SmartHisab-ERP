from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from . import services
from .context import memberships, resolve, switch_branch, switch_business
from .forms import MemberForm, NameForm, RoleForm
from .models import Grant
from apps.subscriptions.policy import policy, require_access


@login_required
def home(request):
    data = {"memberships": memberships(request.user)}
    from apps.subscriptions.models import Announcement, SupportGrant
    from django.utils import timezone
    data["announcements"] = Announcement.objects.order_by("-pk")[:5]
    if request.user.is_staff:
        data["support_grants"] = SupportGrant.objects.filter(operator=request.user, ends__gt=timezone.now(),
            revoked=False, business__active=True).select_related("business")
    if request.session.get("business"):
        try:
            ctx = resolve(request.user, request.session)
        except Http404:
            request.session.pop("branch", None)
            request.session.pop("business", None)
        else:
            terms = policy(ctx.business)
            from apps.onboarding.models import Progress
            from apps.onboarding.services import eligible
            if eligible(ctx, terms):
                progress = Progress.objects.filter(business=ctx.business).first()
                from apps.onboarding.forms import TITLES, tr
                step = progress.step if progress else 1
                data.update(setup_step=step, setup_title=tr(*TITLES[step - 1]) if step <= 12 else "",
                            setup_reviewed=len(progress.completed) + len(progress.skipped) if progress else 0,
                            setup_skipped=len(progress.skipped) if progress else 0)
            from apps.engagement.services import available
            data["engagement_read"] = ctx.branch and bool(available(ctx))
            from apps.industry.policy import visible, can_setup
            data["industry_read"] = ctx.branch and (can_setup(ctx) or bool(visible(ctx)))
            data["full_branch"] = ctx.branch and ctx.full_branch()
            if ctx.branch:
                from apps.industry.operations import available as operations_links
                data["operations_links"] = operations_links(ctx, terms, complete=data["full_branch"])
            data["integration_read"] = data["full_branch"] and ctx.allows("integrations.manage") and terms.permits("integrations", "read")
            data["catalogue_read"] = terms.permits("catalogue") and ctx.allows("product.view")
            data["pos_read"] = ctx.branch and terms.permits("pos") and ctx.allows("pos.sell")
            data["pos_review"] = ctx.branch and terms.permits("pos") and ctx.allows(Grant.POS_REVIEW)
            data["books_read"] = ctx.branch and terms.permits("accounting") and ctx.allows("books.view")
            data["corrections_read"] = ctx.branch and terms.permits("corrections") and any(
                ctx.allows(g) for g in ("correct.request","correct.approve","correct.post"))
            data["trading_read"] = ctx.branch and terms.permits("purchasing") and ctx.allows("trade.view")
            data.update(ctx=ctx, terms=terms, team_read=terms.permits("team"), team_write=terms.permits("team", "write"),
                        business_write=terms.permits("business", "write"), branch_read=terms.permits("branch"),
                        branches=ctx.branches() if terms.permits("branch") else [],
                        grants=[g for g in Grant.values if ctx.allows(g) and terms.permits(g.split(".")[0],
                                "read" if g == Grant.WAREHOUSE_VIEW else "write")])
            if ctx.branch and ctx.allows(Grant.WAREHOUSE_VIEW) and terms.permits("warehouse"):
                data["warehouses"] = ctx.warehouses()
            if ctx.owner and terms.permits("team"):
                data["roles"] = ctx.business.role_set.order_by("name")
                data["members"] = ctx.business.membership_set.select_related("user", "role").order_by("user__email")
    return render(request, "workspace.html", data)


@login_required
@require_POST
def switch(request, kind):
    try:
        pk = int(request.POST["id"])
    except (ValueError, KeyError):
        return HttpResponseBadRequest("Select a location or business.")
    if kind == "business":
        switch_business(request, pk)
    elif kind == "branch":
        if str(request.session.get("business")) != request.POST.get("business"):
            raise PermissionDenied
        switch_branch(request, pk)
    else:
        raise Http404
    return redirect("workspace:home")


@login_required
def business_create(request):
    form = NameForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        business = services.open_business(request.user, form.cleaned_data["name"], self_service=True)
        switch_business(request, business.pk)
        return redirect("workspace:home")
    return render(request, "form.html", {"form": form, "title": "Create business"})


@login_required
def manage(request, action, target=None):
    ctx = resolve(request.user, request.session)
    require_access(ctx.business, {"role": "team", "member": "team"}.get(action, action), "write")
    initial = {}
    if action in ("business", "member", "role"):
        if not ctx.owner:
            raise PermissionDenied
        if action == "business":
            initial["name"] = ctx.business.name
        if target and action == "role":
            role = get_object_or_404(ctx.business.role_set, pk=target)
            initial = {"name": role.name, "grants": role.grants}
        if target and action == "member":
            member = get_object_or_404(ctx.business.membership_set.exclude(user_id=ctx.business.owner_id), pk=target)
            initial = {"email": member.user.email, "role": member.role_id, "active": member.active}
            if policy(ctx.business).permits("branch"):
                initial["warehouses"] = ctx.locations(across=True).filter(
                    warehouseaccess__assignment__membership=member).values_list("pk", flat=True)
                initial["branches"] = member.branchaccess_set.values_list("branch_id", flat=True)
    elif action in ("branch", "warehouse"):
        operation = "edit" if target else "create"
        if not ctx.allows(f"{action}.{operation}"):
            raise PermissionDenied
        if action == "warehouse" and not ctx.branch:
            raise Http404
        if target:
            rows = ctx.branches() if action == "branch" else ctx.locations()
            initial["name"] = get_object_or_404(rows, pk=target).name
    else:
        raise Http404
    from apps.onboarding.links import linked_setup
    guided = linked_setup(request, ctx, 11) if action in ("member", "role") else None
    args = [request.POST if request.method == "POST" else None]
    if action == "member":
        form = MemberForm(*args, context=ctx, initial=initial)
        if target:
            form.fields["email"].disabled = True
    elif action == "role":
        form = RoleForm(*args, initial=initial)
    else:
        form = NameForm(*args, initial=initial)
    if request.method == "POST" and form.is_valid():
        if (request.POST.get("business"), request.POST.get("branch")) != (
                str(ctx.business.pk), str(ctx.branch.pk) if ctx.branch else ""):
            raise PermissionDenied("Workspace changed. Reload the form.")
        try:
            services.manage(request.user, request.session, action, form.cleaned_data, target=target,
                            expected_business=ctx.business.pk, expected_branch=ctx.branch.pk if ctx.branch else None)
        except ValidationError as exc:
            form.add_error(None, " ".join(exc.messages))
        else:
            if guided:
                return redirect("workspace:setup", ctx.business.pk)
            return redirect("workspace:home")
    if action in ("member", "role"):
        from .presentation import team_editor
        return render(request, "team_editor.html", {"ctx": ctx, "setup_return": guided, **team_editor(form, action, target)})
    return render(request, "form.html", {"form": form, "ctx": ctx, "action": action, "editing": bool(target or action == "business")})
