from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("trading", "0002_ledger_integrity")]
    operations = [migrations.AlterField(
        model_name="movement", name="unit_cost",
        field=models.DecimalField(max_digits=31, decimal_places=6, default=0),
    )]
