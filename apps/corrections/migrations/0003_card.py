from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("corrections", "0002_posting_guards"), ("accounting", "0006_shop_wallet")]
    operations = [
        migrations.AddField(
            model_name="settlement", name="card",
            field=models.DecimalField(decimal_places=2, default=0, max_digits=20),
        ),
    ]
