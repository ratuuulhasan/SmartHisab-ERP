from django.db import migrations


def install(apps, editor):
    if editor.connection.vendor != "postgresql":
        return
    for table in ("invoice", "meterevent"):
        editor.execute(f"ALTER TABLE subscriptions_{table} ADD CONSTRAINT {table}_coverage_scope "
                       "FOREIGN KEY (business_id, coverage_id) REFERENCES subscriptions_coverage (business_id, id)")
    # Changing package terms creates a new revision. Settlement changes only state and linkage.
    editor.execute("""
        CREATE FUNCTION subscriptions_protect_history() RETURNS trigger LANGUAGE plpgsql AS $$
        DECLARE allowed text[] := ARRAY[]::text[];
        BEGIN
            IF TG_TABLE_NAME = 'subscriptions_edition' THEN
                allowed := ARRAY['sellable'];
            ELSIF TG_TABLE_NAME = 'subscriptions_invoice' AND to_jsonb(OLD)->>'status' = 'open' THEN
                allowed := ARRAY['status', 'coverage_id'];
            ELSIF TG_TABLE_NAME = 'subscriptions_payment' AND to_jsonb(OLD)->>'status' = 'pending' THEN
                allowed := ARRAY['status', 'reason', 'reviewed_by_id', 'reviewed_at'];
            END IF;
            IF (to_jsonb(NEW) - allowed) IS DISTINCT FROM (to_jsonb(OLD) - allowed) THEN
                RAISE EXCEPTION 'Published billing history is immutable' USING ERRCODE = '23514';
            END IF;
            RETURN NEW;
        END $$;
    """)
    for table in ("edition", "price", "invoice", "payment"):
        editor.execute(f"CREATE TRIGGER protect_{table}_history BEFORE UPDATE ON subscriptions_{table} "
                       "FOR EACH ROW EXECUTE FUNCTION subscriptions_protect_history()")


def uninstall(apps, editor):
    if editor.connection.vendor != "postgresql":
        return
    for table in ("edition", "price", "invoice", "payment"):
        editor.execute(f"DROP TRIGGER protect_{table}_history ON subscriptions_{table}")
    editor.execute("DROP FUNCTION subscriptions_protect_history()")
    for table in ("invoice", "meterevent"):
        editor.execute(f"ALTER TABLE subscriptions_{table} DROP CONSTRAINT {table}_coverage_scope")


class Migration(migrations.Migration):
    dependencies = [("subscriptions", "0004_billing_invariants")]
    operations = [migrations.RunPython(install, uninstall)]
