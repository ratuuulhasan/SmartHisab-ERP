from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("pos", "0005_wallet_requests"), ("accounting", "0006_shop_wallet")]
    operations = [
        migrations.AddField(
            model_name="receipt", name="card",
            field=models.DecimalField(decimal_places=2, default=0, max_digits=20),
        ),
    ]
