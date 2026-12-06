from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [("catalogue","0002_tenant_references"), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name="ProductImport", fields=[
            ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
            ("created",models.DateTimeField(auto_now_add=True)),("applied",models.DateTimeField(null=True)),
            ("state",models.CharField(max_length=10)),("count",models.PositiveIntegerField()),
            ("rows",models.JSONField(default=list)),("errors",models.JSONField(default=list)),
            ("actor",models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,to=settings.AUTH_USER_MODEL)),
            ("branch",models.ForeignKey(null=True,on_delete=django.db.models.deletion.PROTECT,to="tenants.branch")),
            ("business",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,to="tenants.business")),
        ],options={"constraints":[models.UniqueConstraint(fields=("business","id"),name="productimport_scope_id")]}),
        migrations.RunSQL("ALTER TABLE catalogue_productimport ADD CONSTRAINT import_branch_scope FOREIGN KEY (business_id,branch_id) REFERENCES tenants_branch(business_id,id)",
                          "ALTER TABLE catalogue_productimport DROP CONSTRAINT import_branch_scope"),
    ]
