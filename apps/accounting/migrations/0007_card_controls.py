from django.db import migrations


def guards(editor, installing):
    for function in ("pos_check_receipt", "correction_settlement_guard"):
        old, new = "NEW.cash+NEW.bank", "NEW.cash+NEW.card+NEW.bank"
        before, after = (old, new) if installing else (new, old)
        with editor.connection.cursor() as cursor:
            cursor.execute("SELECT pg_get_functiondef(%s::regprocedure)", [function + "()"])
            definition = cursor.fetchone()[0]
        if definition.count(before) != 1:
            raise RuntimeError("Unexpected receipt or settlement guard")
        editor.execute(definition.replace(before, after), params=None)


def install(apps, editor):
    editor.execute("""
        DO $$ BEGIN
            IF EXISTS (SELECT FROM trading_controlaccount WHERE lower(name) IN ('card clearing','card fees'))
               OR EXISTS (SELECT FROM accounting_accountdetail WHERE code IN ('1040','5330'))
            THEN RAISE EXCEPTION 'Card account collision. Review custom chart before upgrading.'; END IF;
        END $$;
        ALTER TABLE pos_receipt ADD CONSTRAINT receipt_card_valid CHECK (card>=0 AND card<>'NaN'::numeric);
        ALTER TABLE corrections_settlement ADD CONSTRAINT refund_card_valid CHECK (card>=0 AND card<>'NaN'::numeric);
        CREATE UNIQUE INDEX card_deposit_once ON trading_document(source_id) WHERE operation='card_settle';
        CREATE FUNCTION card_check_event() RETURNS trigger LANGUAGE plpgsql AS $$
        DECLARE d trading_document; gross numeric; banked numeric; fees numeric;
        BEGIN
            SELECT * INTO STRICT d FROM trading_document WHERE id=NEW.document_id;
            IF d.operation IN ('sale','collection') THEN
                SELECT card INTO gross FROM pos_receipt WHERE document_id=d.id;
                IF gross IS DISTINCT FROM (SELECT COALESCE(sum(j.amount),0) FROM trading_journaltransfer j
                    JOIN trading_controlaccount dr ON dr.id=j.debit_id JOIN trading_controlaccount cr ON cr.id=j.credit_id
                    WHERE j.document_id=d.id AND dr.name='Card clearing' AND cr.name='Receivables')
                THEN RAISE EXCEPTION 'Card receipt mismatch' USING ERRCODE='23514'; END IF;
            ELSIF d.operation IN ('sale_return','purchase_return') THEN
                SELECT card INTO gross FROM corrections_settlement WHERE document_id=d.id;
                IF gross>0 AND (d.operation<>'sale_return' OR gross IS DISTINCT FROM
                    (SELECT sum(j.amount) FROM trading_journaltransfer j
                     JOIN trading_controlaccount dr ON dr.id=j.debit_id JOIN trading_controlaccount cr ON cr.id=j.credit_id
                     WHERE j.document_id=d.id AND dr.name='Return clearing' AND cr.name='Bank'))
                THEN RAISE EXCEPTION 'Card refund mismatch' USING ERRCODE='23514'; END IF;
            ELSIF d.operation='card_settle' THEN
                SELECT r.card INTO gross FROM pos_receipt r JOIN trading_document s ON s.id=r.document_id
                    JOIN trading_postingevent p ON p.document_id=s.id WHERE s.id=d.source_id AND s.business_id=d.business_id
                    AND s.branch_id=d.branch_id AND s.warehouse_id=d.warehouse_id AND s.date<=d.date
                    AND s.currency=d.currency AND s.operation IN ('sale','collection');
                SELECT sum(j.amount) FILTER (WHERE dr.name='Bank' AND cr.name='Card clearing'),
                       coalesce(sum(j.amount) FILTER (WHERE dr.name='Card fees' AND cr.name='Card clearing'),0)
                    INTO banked,fees FROM trading_journaltransfer j JOIN trading_controlaccount dr ON dr.id=j.debit_id
                    JOIN trading_controlaccount cr ON cr.id=j.credit_id WHERE j.document_id=d.id;
                IF gross IS NULL OR gross<=0 OR gross<>d.total OR banked IS NULL OR banked<=0 OR banked+fees<>gross
                  OR gross<>(SELECT sum(amount) FROM trading_journaltransfer WHERE document_id=d.id)
                THEN RAISE EXCEPTION 'Card deposit mismatch' USING ERRCODE='23514'; END IF;
            END IF;
            RETURN NEW;
        END $$;
        CREATE TRIGGER card_event BEFORE INSERT ON trading_postingevent FOR EACH ROW
            WHEN (NEW.document_id IS NOT NULL) EXECUTE FUNCTION card_check_event();
    """)
    guards(editor, True)


def uninstall(apps, editor):
    if (apps.get_model("pos", "Receipt").objects.using(editor.connection.alias).filter(card__gt=0).exists()
            or apps.get_model("corrections", "Settlement").objects.using(editor.connection.alias).filter(card__gt=0).exists()):
        raise RuntimeError("Cannot remove posted card records")
    guards(editor, False)
    editor.execute("""
        DROP TRIGGER card_event ON trading_postingevent;
        DROP FUNCTION card_check_event();
        DROP INDEX card_deposit_once;
        ALTER TABLE pos_receipt DROP CONSTRAINT receipt_card_valid;
        ALTER TABLE corrections_settlement DROP CONSTRAINT refund_card_valid;
    """)


class Migration(migrations.Migration):
    dependencies = [("accounting", "0006_shop_wallet"), ("pos", "0006_card"), ("corrections", "0003_card")]
    operations = [migrations.RunPython(install, uninstall)]
