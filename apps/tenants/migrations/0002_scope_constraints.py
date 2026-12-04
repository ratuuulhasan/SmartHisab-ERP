from django.db import migrations

# Parent keys and business_id must agree even for bulk imports or raw SQL.
RELATIONS = [
    ("warehouse", "branch", "branch"),
    ("membership", "role", "role"),
    ("branchaccess", "branch", "branch"),
    ("branchaccess", "membership", "membership"),
]


def add_constraints(apps, editor):
    if editor.connection.vendor == "postgresql":
        for child, field, parent in RELATIONS:
            editor.execute(f"ALTER TABLE tenants_{child} ADD CONSTRAINT {child}_{field}_tenant_fk "
                           f"FOREIGN KEY (business_id, {field}_id) REFERENCES tenants_{parent}(business_id, id)")


def remove_constraints(apps, editor):
    if editor.connection.vendor == "postgresql":
        for child, field, _ in RELATIONS:
            editor.execute(f"ALTER TABLE tenants_{child} DROP CONSTRAINT {child}_{field}_tenant_fk")


class Migration(migrations.Migration):
    dependencies = [("tenants", "0001_initial")]
    operations = [migrations.RunPython(add_constraints, remove_constraints)]
