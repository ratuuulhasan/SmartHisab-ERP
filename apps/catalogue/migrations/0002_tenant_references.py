from django.db import migrations


LINKS = {
    "unit": {"root": "catalogue_unit"},
    "option": {"attribute": "catalogue_attribute"},
    "product": {"unit": "catalogue_unit", "brand": "catalogue_brand", "category": "catalogue_category"},
    "variant": {"product": "catalogue_product"},
    "component": {"product": "catalogue_product", "variant": "catalogue_variant"},
    "productimage": {"product": "catalogue_product"},
    "selection": {"variant": "catalogue_variant", "option": "catalogue_option"},
    "pricerule": {"variant": "catalogue_variant", "branch": "tenants_branch", "group": "catalogue_pricegroup"},
}


def install(apps, editor):
    if editor.connection.vendor == "postgresql":
        for child, fields in LINKS.items():
            for field, parent in fields.items():
                editor.execute(f"ALTER TABLE catalogue_{child} ADD CONSTRAINT cat_{child}_{field}_scope "
                               f"FOREIGN KEY (business_id,{field}_id) REFERENCES {parent}(business_id,id)")
        for field in ("sku", "barcode"):
            editor.execute(f"ALTER TABLE catalogue_variant ADD CONSTRAINT cat_{field}_format "
                           f"CHECK ({field} COLLATE \"C\" ~ '^[A-Z0-9][A-Z0-9._/-]{{0,47}}$')")


def uninstall(apps, editor):
    if editor.connection.vendor == "postgresql":
        for child, fields in LINKS.items():
            for field in fields:
                editor.execute(f"ALTER TABLE catalogue_{child} DROP CONSTRAINT cat_{child}_{field}_scope")
        for field in ("sku", "barcode"):
            editor.execute(f"ALTER TABLE catalogue_variant DROP CONSTRAINT cat_{field}_format")


class Migration(migrations.Migration):
    dependencies = [("catalogue", "0001_initial")]
    operations = [migrations.RunPython(install, uninstall)]
