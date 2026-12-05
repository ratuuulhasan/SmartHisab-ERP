from django.db import migrations


LINKS = {
    "register":{"warehouse":"tenants_warehouse"},
    "shift":{"register":"pos_register"},
    "producttax":{"product":"catalogue_product"},
    "savedcart":{"branch":"tenants_branch","invoice":"trading_document"},
    "receipt":{"document":"trading_document","shift":"pos_shift"},
}


def install(apps, editor):
    for table, links in LINKS.items():
        for field, target in links.items():
            editor.execute(f"ALTER TABLE pos_{table} ADD CONSTRAINT pos_{table}_{field}_scope "
                           f"FOREIGN KEY (business_id,{field}_id) REFERENCES {target}(business_id,id)")
    editor.execute("ALTER TABLE pos_producttax ADD CONSTRAINT pos_tax_rate CHECK (rate BETWEEN 0 AND 100)")
    editor.execute("ALTER TABLE pos_shift ADD CONSTRAINT pos_drawer_amounts CHECK (opening>=0 AND "
                   "((closed IS NULL AND counted IS NULL AND expected IS NULL) OR "
                   "(closed IS NOT NULL AND counted IS NOT NULL AND expected IS NOT NULL AND counted>=0 AND expected>=0)))")
    editor.execute("ALTER TABLE pos_receipt ADD CONSTRAINT pos_receipt_amounts CHECK "
                   "(cash>=0 AND bank>=0 AND due>=0 AND change>=0)")
    editor.execute("CREATE TRIGGER pos_receipt_immutable BEFORE UPDATE OR DELETE ON pos_receipt "
                   "FOR EACH ROW EXECUTE FUNCTION trade_immutable()")
    editor.execute("CREATE TRIGGER pos_receipt_sealed BEFORE INSERT ON pos_receipt "
                   "FOR EACH ROW EXECUTE FUNCTION trade_sealed()")
    editor.execute("""CREATE FUNCTION pos_check_receipt() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
          IF NOT EXISTS (
              SELECT 1 FROM trading_document d
              JOIN pos_shift s ON s.id=NEW.shift_id
              JOIN pos_register r ON r.id=s.register_id
              WHERE d.id=NEW.document_id AND s.closed IS NULL AND s.cashier_id=d.actor_id
              AND r.warehouse_id=d.warehouse_id AND d.operation IN ('sale','collection')
              AND NEW.cash+NEW.bank+NEW.due=d.total
          ) THEN RAISE EXCEPTION 'Invalid shift or settlement' USING ERRCODE='23514'; END IF;
          RETURN NEW;
        END $$""")
    editor.execute("CREATE TRIGGER pos_receipt_valid BEFORE INSERT ON pos_receipt "
                   "FOR EACH ROW EXECUTE FUNCTION pos_check_receipt()")
    editor.execute("ALTER TABLE pos_savedcart ADD CONSTRAINT pos_invoice_branch FOREIGN KEY (branch_id,invoice_id) "
                   "REFERENCES trading_document(branch_id,id)")
    editor.execute("CREATE TRIGGER pos_closed_shift BEFORE UPDATE OR DELETE ON pos_shift "
                   "FOR EACH ROW WHEN (OLD.closed IS NOT NULL) EXECUTE FUNCTION trade_immutable()")


def uninstall(apps,editor):
    editor.execute("ALTER TABLE pos_savedcart DROP CONSTRAINT pos_invoice_branch")
    editor.execute("DROP TRIGGER pos_receipt_valid ON pos_receipt")
    editor.execute("DROP FUNCTION pos_check_receipt()")
    editor.execute("DROP TRIGGER pos_closed_shift ON pos_shift")
    editor.execute("DROP TRIGGER pos_receipt_sealed ON pos_receipt")
    editor.execute("DROP TRIGGER pos_receipt_immutable ON pos_receipt")
    for table,name in [("receipt","pos_receipt_amounts"),("shift","pos_drawer_amounts"),("producttax","pos_tax_rate")]:
        editor.execute(f"ALTER TABLE pos_{table} DROP CONSTRAINT {name}")
    for table,links in LINKS.items():
        for field in links:
            editor.execute(f"ALTER TABLE pos_{table} DROP CONSTRAINT pos_{table}_{field}_scope")


class Migration(migrations.Migration):
    dependencies = [("pos","0001_initial"),("trading","0003_movement_average_precision")]
    operations = [migrations.RunPython(install,uninstall)]
