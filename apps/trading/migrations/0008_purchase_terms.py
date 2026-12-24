from django.db import migrations, models


def check_accounts(apps, schema_editor):
    alias = schema_editor.connection.alias
    accounts = apps.get_model("trading", "ControlAccount").objects.using(alias)
    details = apps.get_model("accounting", "AccountDetail").objects.using(alias)
    if (details.filter(code="1350").exists() or
            accounts.filter(name__iexact="Input VAT").exclude(
                name="Input VAT", kind="asset", accountdetail__isnull=True).exists()):
        raise RuntimeError("Reserved Input VAT name or code 1350 in use. Review custom accounts before migration.")


class Migration(migrations.Migration):
    dependencies = [("trading", "0007_stock_threshold"), ("accounting", "0001_initial")]
    operations = [
        migrations.RunPython(check_accounts, migrations.RunPython.noop),
        migrations.AddField(model_name="movement", name="purchase_terms",
                            field=models.JSONField(null=True, editable=False)),
    ]
