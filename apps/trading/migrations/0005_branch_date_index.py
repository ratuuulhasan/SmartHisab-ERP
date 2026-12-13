from django.contrib.postgres.operations import AddIndexConcurrently
from django.db import migrations, models


class Migration(migrations.Migration):
    atomic = False
    dependencies = [("trading", "0004_customer_pricing")]
    operations = [
        AddIndexConcurrently(
            model_name="document",
            index=models.Index(fields=["business", "branch", "date", "id"], name="trade_branch_date_idx"),
        ),
    ]
