from django.db import migrations
from django.utils import timezone


def preserve_workspaces(apps, editor):
    Business = apps.get_model("tenants", "Business")
    if not Business.objects.exists():
        return
    Package = apps.get_model("subscriptions", "Package")
    Edition = apps.get_model("subscriptions", "Edition")
    Account = apps.get_model("subscriptions", "Account")
    Coverage = apps.get_model("subscriptions", "Coverage")
    legacy = Edition.objects.create(package=Package.objects.create(name="Phase 01 workspaces"), revision=1,
        sellable=False, features=["business", "branch", "warehouse", "team"], limits={})
    now = timezone.now()
    for pk, active in Business.objects.values_list("pk", "active").iterator():
        Account.objects.create(business_id=pk, state="legacy" if active else "suspended")
        Coverage.objects.create(business_id=pk, edition=legacy, starts=now, kind="legacy")


class Migration(migrations.Migration):
    dependencies = [("subscriptions", "0001_initial")]
    operations = [migrations.RunPython(preserve_workspaces)]
