from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404

from apps.authentication.models import User
from apps.subscriptions.policy import onboard, check_mutation, policy
from .context import resolve
from .models import AccessEvent, Branch, BranchAccess, Business, Grant, Membership, Role, Warehouse, WarehouseAccess


def save_record(record):
    record.full_clean()
    record.save()
    return record


@transaction.atomic
def open_business(user, name, *, trial_edition=None, self_service=False):
    if not User.objects.select_for_update().filter(pk=user.pk, is_active=True).exists():
        raise PermissionDenied
    business = save_record(Business(owner=user, name=name))
    Membership.objects.create(business=business, user=user)
    onboard(business, trial_edition=trial_edition, self_service=self_service)
    AccessEvent.objects.create(business=business, actor=user, action="business.create", target_id=business.pk)
    return business


@transaction.atomic
def manage(user, session, action, values, *, expected_business, expected_branch, target=None):
    ctx = resolve(user, session, lock=True)
    if (expected_business, expected_branch) != (ctx.business.pk, session.get("branch")):
        raise PermissionDenied("Your active workspace changed. Reload this page.")
    record = _change_record(ctx, action, values, target)
    AccessEvent.objects.create(business=ctx.business, actor=user, action=f"{action}.save", target_id=record.pk)
    return record


def _change_record(ctx, action, values, target):
    if action in ("business", "role", "member"):
        if not ctx.owner:
            raise PermissionDenied
        check_mutation(ctx, action, values, target)
        if action == "business":
            ctx.business.name = values["name"]
            return save_record(ctx.business)
        if action == "role":
            role = get_object_or_404(Role, business=ctx.business, pk=target) if target else Role(business=ctx.business)
            if set(values["grants"]) - set(Grant.values):
                raise ValidationError("Unknown permission.")
            role.name = values["name"]
            role.grants = sorted(set(values["grants"]))
            return save_record(role)
        account = User.objects.filter(email=values["email"].strip().lower(), is_active=True).first()
        if not account or account.pk == ctx.business.owner_id:
            raise ValidationError("Enter an eligible registered member email.")
        role = get_object_or_404(Role, business=ctx.business, pk=values["role"].pk)
        requested = {row.pk for row in values["branches"]}
        manage_branches = policy(ctx.business).permits("branch")
        if requested and not manage_branches:
            raise PermissionDenied
        allowed = list(ctx.branches().filter(pk__in=requested))
        if len(allowed) != len(requested):
            raise PermissionDenied
        member, _ = Membership.objects.update_or_create(business=ctx.business, user=account,
                                                       defaults={"role": role, "active": values["active"]})
        selected = {w.pk for w in values.get("warehouses", ())}
        can_assign = manage_branches and policy(ctx.business).permits("warehouse")
        if selected and not can_assign:
            raise PermissionDenied
        if manage_branches:
            assignments = BranchAccess.objects.filter(business=ctx.business, membership=member)
            assignments.exclude(branch_id__in=requested).delete()
            by_branch = {b.pk: assignments.get_or_create(
                business=ctx.business, membership=member, branch=b)[0] for b in allowed}
            if can_assign:
                locations = list(ctx.locations(across=True).filter(pk__in=selected, branch_id__in=requested))
                if len(locations) != len(selected):
                    raise ValidationError("Select warehouses only in the assigned branches.")
                grants = WarehouseAccess.objects.filter(business=ctx.business, assignment__in=assignments)
                grants.exclude(warehouse_id__in=selected).delete()
                WarehouseAccess.objects.bulk_create([
                    WarehouseAccess(business=ctx.business, branch_id=w.branch_id,
                                    assignment=by_branch[w.branch_id], warehouse=w)
                    for w in locations], ignore_conflicts=True)
        return member

    operation = "edit" if target else "create"
    if action not in ("branch", "warehouse") or not ctx.allows(f"{action}.{operation}"):
        raise PermissionDenied
    check_mutation(ctx, action, values, target)
    if action == "branch":
        record = get_object_or_404(ctx.branches(), pk=target) if target else Branch(business=ctx.business)
    else:
        if ctx.branch is None:
            raise ValidationError("Select a branch first.")
        rows = ctx.locations()
        record = get_object_or_404(rows, pk=target) if target else Warehouse(business=ctx.business, branch=ctx.branch)
    record.name = values["name"]
    save_record(record)
    if action == "branch" and not target and not ctx.owner:
        BranchAccess.objects.create(business=ctx.business, membership=ctx.membership, branch=record)
    return record
