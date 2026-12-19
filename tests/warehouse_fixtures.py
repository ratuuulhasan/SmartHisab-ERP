from apps.tenants.models import BranchAccess, WarehouseAccess


def assign(member, warehouse):
    branch, _ = BranchAccess.objects.get_or_create(
        business=member.business, membership=member, branch=warehouse.branch)
    return WarehouseAccess.objects.create(business=member.business, branch=warehouse.branch,
                                          assignment=branch, warehouse=warehouse)


def assign_existing(branch_access):
    for warehouse in branch_access.branch.warehouse_set.all():
        assign(branch_access.membership, warehouse)
