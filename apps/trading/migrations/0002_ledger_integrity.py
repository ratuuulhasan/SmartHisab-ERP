from django.db import migrations


LINKS = {
    "document": {"branch":"tenants_branch", "warehouse":"tenants_warehouse", "contact":"trading_contact",
                 "source":"trading_document"},
    "orderline": {"document":"trading_document", "variant":"catalogue_variant"},
    "journaltransfer": {"document":"trading_document", "debit":"trading_controlaccount","credit":"trading_controlaccount"},
    "balance": {"warehouse":"tenants_warehouse", "variant":"catalogue_variant"},
    "movement": {"document":"trading_document", "warehouse":"tenants_warehouse","variant":"catalogue_variant"},
    "postingevent": {"document":"trading_document"},
}
IMMUTABLE = ("document","orderline","movement","journaltransfer","postingevent")


def install(apps, editor):
    if editor.connection.vendor != "postgresql":
        return
    for child, parents in LINKS.items():
        for field, parent in parents.items():
            editor.execute(f"ALTER TABLE trading_{child} ADD CONSTRAINT trade_{child}_{field}_scope "
                           f"FOREIGN KEY (business_id,{field}_id) REFERENCES {parent}(business_id,id)")
    editor.execute("ALTER TABLE tenants_warehouse ADD CONSTRAINT trade_location_branch UNIQUE (branch_id,id)")
    editor.execute("ALTER TABLE trading_document ADD CONSTRAINT trade_source_branch UNIQUE (branch_id,id), "
                   "ADD CONSTRAINT trade_doc_location UNIQUE (warehouse_id,id), "
                   "ADD CONSTRAINT trade_doc_branch_warehouse FOREIGN KEY (branch_id,warehouse_id) REFERENCES tenants_warehouse(branch_id,id), "
                   "ADD CONSTRAINT trade_doc_branch_source FOREIGN KEY (branch_id,source_id) REFERENCES trading_document(branch_id,id)")
    editor.execute("ALTER TABLE trading_movement ADD CONSTRAINT trade_movement_location "
                   "FOREIGN KEY (warehouse_id,document_id) REFERENCES trading_document(warehouse_id,id)")
    editor.execute("""CREATE FUNCTION trade_immutable() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN RAISE EXCEPTION 'Posted ledger records are immutable' USING ERRCODE='23514'; END $$""")
    for table in IMMUTABLE:
        editor.execute(f"CREATE TRIGGER protect_posted BEFORE UPDATE OR DELETE ON trading_{table} "
                       "FOR EACH ROW EXECUTE FUNCTION trade_immutable()")
    editor.execute("""CREATE FUNCTION trade_sealed() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
          IF EXISTS (SELECT 1 FROM trading_postingevent WHERE document_id = NEW.document_id) THEN
            RAISE EXCEPTION 'Document is already posted' USING ERRCODE='23514';
          END IF;
          RETURN NEW;
        END $$""")
    for table in ("orderline","movement","journaltransfer"):
        editor.execute(f"CREATE TRIGGER sealed BEFORE INSERT ON trading_{table} FOR EACH ROW EXECUTE FUNCTION trade_sealed()")


def uninstall(apps, editor):
    if editor.connection.vendor != "postgresql":
        return
    for table in ("orderline","movement","journaltransfer"):
        editor.execute(f"DROP TRIGGER sealed ON trading_{table}")
    editor.execute("DROP FUNCTION trade_sealed()")
    for table in IMMUTABLE:
        editor.execute(f"DROP TRIGGER protect_posted ON trading_{table}")
    editor.execute("DROP FUNCTION trade_immutable()")
    editor.execute("ALTER TABLE trading_movement DROP CONSTRAINT trade_movement_location")
    editor.execute("ALTER TABLE trading_document DROP CONSTRAINT trade_doc_branch_warehouse, "
                   "DROP CONSTRAINT trade_doc_branch_source, DROP CONSTRAINT trade_doc_location, "
                   "DROP CONSTRAINT trade_source_branch")
    editor.execute("ALTER TABLE tenants_warehouse DROP CONSTRAINT trade_location_branch")
    for child, parents in LINKS.items():
        for field in parents:
            editor.execute(f"ALTER TABLE trading_{child} DROP CONSTRAINT trade_{child}_{field}_scope")


class Migration(migrations.Migration):
    dependencies = [("trading","0001_initial")]
    operations = [migrations.RunPython(install, uninstall)]
