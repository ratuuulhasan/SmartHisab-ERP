from django.db import migrations

LINKS = {
    "request":{"warehouse":"tenants_warehouse","destination":"tenants_warehouse","source":"trading_document"},
    "action":{"request":"corrections_request","document":"trading_document"},
    "returnline":{"source":"trading_document","document":"trading_document","variant":"catalogue_variant"},
    "settlement":{"document":"trading_document","replacement":"trading_document","shift":"pos_shift"},
}


def receipt_guard(editor, with_credit):
    components = "NEW.cash+NEW.bank+NEW.due" + ("+NEW.credit" if with_credit else "")
    editor.execute(f"""CREATE OR REPLACE FUNCTION pos_check_receipt() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
          IF NOT EXISTS (
              SELECT 1 FROM trading_document d JOIN pos_shift s ON s.id=NEW.shift_id
              JOIN pos_register r ON r.id=s.register_id
              WHERE d.id=NEW.document_id AND s.closed IS NULL AND s.cashier_id=d.actor_id
                AND r.warehouse_id=d.warehouse_id AND d.operation IN ('sale','collection')
                AND {components}=d.total
          ) THEN RAISE EXCEPTION 'Invalid shift or settlement' USING ERRCODE='23514'; END IF;
          RETURN NEW;
        END $$""")


def install(apps,editor):
    receipt_guard(editor,True)
    editor.execute("ALTER TABLE pos_receipt ADD CONSTRAINT pos_nonnegative_credit CHECK (credit>=0)")
    for table,refs in LINKS.items():
        for field,parent in refs.items():
            editor.execute(f"ALTER TABLE corrections_{table} ADD CONSTRAINT corr_{table}_{field} "
                           f"FOREIGN KEY (business_id,{field}_id) REFERENCES {parent}(business_id,id)")
    editor.execute("ALTER TABLE corrections_settlement ADD CONSTRAINT corr_nonnegative CHECK "
                   "(applied_due>=0 AND cash>=0 AND bank>=0 AND credit>=0 AND exchanged>=0)")
    editor.execute("ALTER TABLE trading_document ADD CONSTRAINT corr_doc_source UNIQUE (source_id,id)")
    editor.execute("ALTER TABLE corrections_returnline ADD CONSTRAINT corr_original_line "
                   "FOREIGN KEY (source_id,document_id) REFERENCES trading_document(source_id,id)")
    editor.execute("ALTER TABLE corrections_request ADD CONSTRAINT corr_source_location "
                   "FOREIGN KEY (warehouse_id,source_id) REFERENCES trading_document(warehouse_id,id)")
    editor.execute("""CREATE FUNCTION correction_settlement_guard() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
          IF NOT EXISTS (SELECT 1 FROM trading_document d WHERE d.id=NEW.document_id
              AND d.operation IN ('sale_return','purchase_return')
              AND NEW.applied_due+NEW.cash+NEW.bank+NEW.credit+NEW.exchanged=d.total
              AND (NEW.cash=0 OR EXISTS (SELECT 1 FROM pos_shift s JOIN pos_register r ON r.id=s.register_id
                   JOIN tenants_warehouse w ON w.id=r.warehouse_id WHERE s.id=NEW.shift_id AND s.closed IS NULL
                   AND s.cashier_id=d.actor_id AND w.branch_id=d.branch_id))
              AND ((NEW.replacement_id IS NULL AND NEW.exchanged=0) OR EXISTS (
                   SELECT 1 FROM trading_document rep JOIN pos_receipt receipt ON receipt.document_id=rep.id
                   WHERE rep.id=NEW.replacement_id AND rep.operation='sale' AND rep.branch_id=d.branch_id
                   AND rep.contact_id IS NOT DISTINCT FROM d.contact_id AND receipt.credit=NEW.exchanged)))
          THEN RAISE EXCEPTION 'Invalid return settlement' USING ERRCODE='23514'; END IF;
          RETURN NEW;
        END $$""")
    editor.execute("CREATE TRIGGER settlement_guard BEFORE INSERT ON corrections_settlement "
                   "FOR EACH ROW EXECUTE FUNCTION correction_settlement_guard()")
    for table in ("action","returnline","settlement"):
        editor.execute(f"CREATE TRIGGER protect BEFORE UPDATE OR DELETE ON corrections_{table} "
                       "FOR EACH ROW EXECUTE FUNCTION trade_immutable()")
    for table in ("returnline","settlement"):
        editor.execute(f"CREATE TRIGGER sealed BEFORE INSERT ON corrections_{table} FOR EACH ROW EXECUTE FUNCTION trade_sealed()")
    editor.execute("""CREATE FUNCTION correction_request_guard() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
          IF (to_jsonb(NEW)-'state') IS DISTINCT FROM (to_jsonb(OLD)-'state') THEN
            RAISE EXCEPTION 'Proposal content is immutable' USING ERRCODE='23514';
          END IF;
          IF NOT ((OLD.state='draft' AND NEW.state IN ('approved','rejected','cancelled'))
            OR (OLD.state='approved' AND (NEW.state='cancelled' OR
                (OLD.kind='transfer' AND NEW.state='dispatched') OR
                (OLD.kind<>'transfer' AND NEW.state='posted')))
            OR (OLD.state='dispatched' AND NEW.state IN ('received','recalled'))) THEN
            RAISE EXCEPTION 'Invalid correction transition' USING ERRCODE='23514';
          END IF;
          RETURN NEW;
        END $$""")
    editor.execute("CREATE TRIGGER proposal BEFORE UPDATE ON corrections_request FOR EACH ROW EXECUTE FUNCTION correction_request_guard()")


def uninstall(apps,editor):
    editor.execute("DROP TRIGGER settlement_guard ON corrections_settlement")
    editor.execute("DROP FUNCTION correction_settlement_guard()")
    editor.execute("ALTER TABLE corrections_request DROP CONSTRAINT corr_source_location")
    editor.execute("ALTER TABLE corrections_returnline DROP CONSTRAINT corr_original_line")
    editor.execute("ALTER TABLE trading_document DROP CONSTRAINT corr_doc_source")
    editor.execute("DROP TRIGGER proposal ON corrections_request")
    editor.execute("DROP FUNCTION correction_request_guard()")
    for table in ("returnline","settlement"):
        editor.execute(f"DROP TRIGGER sealed ON corrections_{table}")
    for table in ("action","returnline","settlement"):
        editor.execute(f"DROP TRIGGER protect ON corrections_{table}")
    for table,refs in LINKS.items():
        for field in refs:
            editor.execute(f"ALTER TABLE corrections_{table} DROP CONSTRAINT corr_{table}_{field}")
    editor.execute("ALTER TABLE corrections_settlement DROP CONSTRAINT corr_nonnegative")
    editor.execute("ALTER TABLE pos_receipt DROP CONSTRAINT pos_nonnegative_credit")
    receipt_guard(editor,False)


class Migration(migrations.Migration):
    dependencies = [("corrections","0001_initial"),("pos","0003_receipt_credit")]
    operations = [migrations.RunPython(install,uninstall)]
