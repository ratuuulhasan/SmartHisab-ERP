from dataclasses import dataclass
from django.core.exceptions import PermissionDenied
from django.db.models import F, Q
from django.shortcuts import get_object_or_404
from .models import AccessEvent, Branch, Business, Membership, Warehouse
from apps.subscriptions.policy import require_access


def memberships(user):
    return Membership.objects.filter(user=user, user__is_active=True, active=True,
                                     business__active=True).select_related("business", "role")


@dataclass(frozen=True)
class TenantContext:
    membership: Membership
    branch: Branch | None

    @property
    def business(self):
        return self.membership.business

    @property
    def owner(self):
        return self.membership.user_id == self.business.owner_id

    def allows(self, grant):
        role = self.membership.role
        return self.owner or bool(role and role.business_id == self.business.pk and grant in role.grants)

    def branches(self):
        rows = Branch.objects.filter(business=self.business)
        if not self.owner:
            rows = rows.filter(branchaccess__membership=self.membership, branchaccess__business=self.business)
        return rows.order_by("name", "pk")

    def locations(self, *, across=False):
        """Row scope only. Callers still enforce their operation and subscription."""
        rows = Warehouse.objects.filter(business=self.business)
        if not across:
            rows = rows.filter(branch=self.branch)
        if not self.owner:
            rows = rows.filter(
                warehouseaccess__business=self.business,
                warehouseaccess__assignment__membership=self.membership,
                warehouseaccess__assignment__business=self.business,
                warehouseaccess__assignment__membership__active=True,
                warehouseaccess__assignment__branch_id=F("branch_id"),
            )
        return rows

    def documents(self, rows):
        rows = rows.filter(business=self.business, branch=self.branch)
        if self.owner:
            return rows
        visible = self.locations()
        return rows.filter(
            Q(warehouse__isnull=True) | Q(warehouse__in=visible),
            Q(source__warehouse__isnull=True) | Q(source__warehouse__in=visible),
        )

    def full_branch(self):
        return self.owner or not Warehouse.objects.filter(
            business=self.business, branch=self.branch).exclude(pk__in=self.locations()).exists()

    def require_full_branch(self):
        """A partial branch snapshot must never stand in for complete books or stock feeds."""
        if not self.full_branch():
            raise PermissionDenied

    def warehouses(self):
        require_access(self.business, "warehouse")
        if not self.allows("warehouse.view"):
            raise PermissionDenied
        return self.locations().order_by("name", "pk")


def resolve(user, session, *, lock=False):
    if lock:
        # Serialize scope changes, then read grants in a fresh statement.
        get_object_or_404(Business.objects.select_for_update(), pk=session.get("business"),
                          pk__in=memberships(user).values("business_id"))
    member = get_object_or_404(memberships(user), business_id=session.get("business"))
    ctx = TenantContext(member, None)
    if session.get("branch") is None:
        return ctx
    return TenantContext(member, get_object_or_404(ctx.branches(), pk=session["branch"]))


def switch_business(request, pk):
    member = get_object_or_404(memberships(request.user), business_id=pk)
    AccessEvent.objects.create(business=member.business, actor=request.user, action="business.switch", target_id=pk)
    request.session["business"] = member.business_id
    request.session.pop("branch", None)


def switch_branch(request, pk):
    # Permit recovery if the previous branch assignment was revoked.
    member = get_object_or_404(memberships(request.user), business_id=request.session.get("business"))
    branch = get_object_or_404(TenantContext(member, None).branches(), pk=pk)
    require_access(member.business, "branch")
    AccessEvent.objects.create(business=member.business, actor=request.user, action="branch.switch", target_id=pk)
    request.session["branch"] = branch.pk
