from django.db import migrations


LINKS = {
    "accountdetail": {"account":"trading_controlaccount"},
    "memo": {"document":"trading_document"},
    "period": {"year":"accounting_fiscalyear"},
    "statement": {"branch":"tenants_branch"},
    "bankmatch": {"statement":"accounting_statement","pair":"trading_journaltransfer"},
}


def install(apps, editor):
    for child, fields in LINKS.items():
        for field, parent in fields.items():
            editor.execute(f"ALTER TABLE accounting_{child} ADD CONSTRAINT books_{child}_{field}_scope "
                           f"FOREIGN KEY (business_id,{field}_id) REFERENCES {parent}(business_id,id)")
    for child in ("memo","statement","bankmatch"):
        editor.execute(f"CREATE TRIGGER books_fixed BEFORE UPDATE OR DELETE ON accounting_{child} "
                       "FOR EACH ROW EXECUTE FUNCTION trade_immutable()")
    editor.execute("""
        CREATE FUNCTION books_period_guard() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            PERFORM id FROM tenants_business WHERE id=NEW.business_id FOR UPDATE;
            IF EXISTS (SELECT FROM accounting_period WHERE business_id=NEW.business_id
                       AND locked AND NEW.date BETWEEN start AND "end") THEN
                RAISE EXCEPTION 'Accounting period is locked' USING ERRCODE='23514';
            END IF;
            RETURN NEW;
        END $$;
        CREATE TRIGGER books_period BEFORE INSERT ON trading_document FOR EACH ROW EXECUTE FUNCTION books_period_guard();
        CREATE FUNCTION books_no_unlock() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF TG_OP='DELETE' OR (to_jsonb(NEW)-TG_ARGV[0])<>(to_jsonb(OLD)-TG_ARGV[0])
               OR (to_jsonb(OLD)->>TG_ARGV[0])::boolean AND NOT (to_jsonb(NEW)->>TG_ARGV[0])::boolean THEN
                RAISE EXCEPTION 'Fiscal calendar and closed periods are permanent' USING ERRCODE='23514';
            END IF;
            RETURN NEW;
        END $$;
        CREATE TRIGGER books_lock BEFORE UPDATE OR DELETE ON accounting_period FOR EACH ROW EXECUTE FUNCTION books_no_unlock('locked');
        CREATE TRIGGER books_close BEFORE UPDATE OR DELETE ON accounting_fiscalyear FOR EACH ROW EXECUTE FUNCTION books_no_unlock('closed');
        CREATE TRIGGER books_account_fixed BEFORE UPDATE OR DELETE ON trading_controlaccount
            FOR EACH ROW EXECUTE FUNCTION trade_immutable();
        CREATE FUNCTION books_account_detail_guard() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF TG_OP='DELETE' OR (to_jsonb(NEW)-'active')<>(to_jsonb(OLD)-'active') THEN
                RAISE EXCEPTION 'Posted account classification is permanent' USING ERRCODE='23514';
            END IF;
            RETURN NEW;
        END $$;
        CREATE TRIGGER books_account_class BEFORE UPDATE OR DELETE ON accounting_accountdetail
            FOR EACH ROW EXECUTE FUNCTION books_account_detail_guard();
        CREATE FUNCTION books_bank_line() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF NOT EXISTS (
                SELECT FROM accounting_statement s JOIN trading_journaltransfer j ON j.id=NEW.pair_id
                JOIN trading_document d ON d.id=j.document_id
                JOIN trading_postingevent event ON event.document_id=d.id
                JOIN trading_controlaccount dr ON dr.id=j.debit_id JOIN trading_controlaccount cr ON cr.id=j.credit_id
                WHERE s.id=NEW.statement_id AND s.branch_id=d.branch_id AND d.date<=s."end"
                AND NEW.date BETWEEN s.start AND s."end" AND trim(NEW.reference)<>''
                AND ((dr.name='Bank' AND NEW.value=j.amount) OR (cr.name='Bank' AND NEW.value=-j.amount))
            ) THEN RAISE EXCEPTION 'Invalid bank statement match' USING ERRCODE='23514'; END IF;
            RETURN NEW;
        END $$;
        CREATE TRIGGER books_line BEFORE INSERT ON accounting_bankmatch FOR EACH ROW EXECUTE FUNCTION books_bank_line();
        CREATE FUNCTION books_bank_total() RETURNS trigger LANGUAGE plpgsql AS $$
        DECLARE s accounting_statement;
        BEGIN
            IF TG_TABLE_NAME='accounting_statement' THEN s := NEW;
            ELSE SELECT * INTO s FROM accounting_statement WHERE id=NEW.statement_id;
            END IF;
            IF s.closing <> s.opening + COALESCE((SELECT sum(value) FROM accounting_bankmatch WHERE statement_id=s.id),0)
                THEN RAISE EXCEPTION 'Bank statement is unbalanced' USING ERRCODE='23514'; END IF;
            RETURN NULL;
        END $$;
        CREATE CONSTRAINT TRIGGER books_statement_total AFTER INSERT ON accounting_statement DEFERRABLE INITIALLY DEFERRED
            FOR EACH ROW EXECUTE FUNCTION books_bank_total();
        CREATE CONSTRAINT TRIGGER books_match_total AFTER INSERT ON accounting_bankmatch DEFERRABLE INITIALLY DEFERRED
            FOR EACH ROW EXECUTE FUNCTION books_bank_total();
    """)


def uninstall(apps, editor):
    editor.execute("DROP TRIGGER books_account_fixed ON trading_controlaccount; DROP FUNCTION books_account_detail_guard() CASCADE")
    editor.execute("DROP FUNCTION books_bank_line() CASCADE; DROP FUNCTION books_bank_total() CASCADE; DROP FUNCTION books_period_guard() CASCADE; DROP FUNCTION books_no_unlock() CASCADE")
    for child in ("memo","statement","bankmatch"):
        editor.execute(f"DROP TRIGGER books_fixed ON accounting_{child}")
    for child, fields in LINKS.items():
        for field in fields:
            editor.execute(f"ALTER TABLE accounting_{child} DROP CONSTRAINT books_{child}_{field}_scope")


class Migration(migrations.Migration):
    dependencies = [("accounting","0001_initial"),("corrections","0002_posting_guards")]
    operations = [migrations.RunPython(install,uninstall)]
