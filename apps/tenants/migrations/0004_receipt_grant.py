from django.db import migrations


def preserve_seller_access(apps, schema_editor):
    roles = apps.get_model("tenants", "Role").objects.using(schema_editor.connection.alias)
    for role in roles.filter(grants__contains=["pos.sell"]).iterator():
        if "pos.print" not in role.grants:
            role.grants = [*role.grants, "pos.print"]
            role.save(using=schema_editor.connection.alias, update_fields=["grants"])


class Migration(migrations.Migration):
    dependencies = [("tenants", "0003_accessevent")]
    # Earlier versions ignore this grant. Keep operator decisions across rollback.
    operations = [migrations.RunPython(preserve_seller_access, migrations.RunPython.noop)]
