"""Validate new postings at their seal. Never rewrite historical documents."""
from django.db import migrations


FORWARD = """
CREATE FUNCTION books_calendar_check() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    y accounting_fiscalyear;
    p accounting_period;
    expected date;
BEGIN
    PERFORM id FROM tenants_business WHERE id=NEW.business_id FOR UPDATE;
    IF TG_TABLE_NAME = 'accounting_period' THEN
        SELECT * INTO y FROM accounting_fiscalyear WHERE id=NEW.year_id FOR UPDATE;
        IF y.closed OR NEW.start < y.start OR NEW."end" > y."end" OR NEW.start > NEW."end"
           OR (NEW.locked AND NEW."end" > (CURRENT_TIMESTAMP AT TIME ZONE 'Asia/Dhaka')::date)
           OR EXISTS (SELECT FROM accounting_period WHERE year_id=y.id AND id<>NEW.id
                      AND start<=NEW."end" AND "end">=NEW.start) THEN
            RAISE EXCEPTION 'Invalid or closed fiscal period' USING ERRCODE='23514';
        END IF;
    ELSE
        IF EXISTS (SELECT FROM accounting_fiscalyear WHERE business_id=NEW.business_id AND id<>NEW.id
                   AND start<=NEW."end" AND "end">=NEW.start) THEN
            RAISE EXCEPTION 'Overlapping fiscal years' USING ERRCODE='23514';
        END IF;
        IF NEW.closed THEN
            expected := NEW.start;
            FOR p IN SELECT * FROM accounting_period WHERE year_id=NEW.id ORDER BY start LOOP
                IF NOT p.locked OR p.start<>expected OR p."end"<p.start THEN
                    RAISE EXCEPTION 'Fiscal periods are incomplete or open' USING ERRCODE='23514';
                END IF;
                expected := p."end"+1;
            END LOOP;
            IF expected<>NEW."end"+1 THEN
                RAISE EXCEPTION 'Incomplete fiscal year' USING ERRCODE='23514';
            END IF;
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER calendar_year BEFORE INSERT OR UPDATE ON accounting_fiscalyear
    FOR EACH ROW EXECUTE FUNCTION books_calendar_check();
CREATE TRIGGER calendar_period BEFORE INSERT OR UPDATE ON accounting_period
    FOR EACH ROW EXECUTE FUNCTION books_calendar_check();

CREATE UNIQUE INDEX books_one_reversal ON trading_document(source_id) WHERE operation='reverse';

CREATE FUNCTION books_validate_seal() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    d trading_document;
    source_doc trading_document;
    amount_posted numeric;
    stock_change numeric;
BEGIN
    SELECT * INTO STRICT d FROM trading_document WHERE id=NEW.document_id FOR UPDATE;
    PERFORM id FROM tenants_business WHERE id=d.business_id FOR UPDATE;
    IF EXISTS (SELECT FROM accounting_period WHERE business_id=d.business_id AND locked
               AND d.date BETWEEN start AND "end")
       OR EXISTS (SELECT FROM accounting_fiscalyear WHERE business_id=d.business_id AND closed
                  AND d.date BETWEEN start AND "end") THEN
        RAISE EXCEPTION 'Posting date is locked' USING ERRCODE='23514';
    END IF;
    SELECT coalesce(sum(j.amount),0),
           coalesce(sum(CASE WHEN dr.name='Stock' THEN j.amount WHEN cr.name='Stock' THEN -j.amount ELSE 0 END),0)
      INTO amount_posted, stock_change
      FROM trading_journaltransfer j JOIN trading_controlaccount dr ON dr.id=j.debit_id
      JOIN trading_controlaccount cr ON cr.id=j.credit_id WHERE j.document_id=d.id;
    IF d.total<0 OR d.total='NaN'::numeric OR amount_posted='NaN'::numeric
       OR (d.operation IN ('journal','expense','income','transfer','book_pay','book_collect',
                           'opening_ar','opening_ap','payment','collection') AND d.total=0)
       OR (d.operation<>'order' AND d.total>0 AND amount_posted=0)
       OR (d.operation IN ('journal','expense','income','transfer','book_pay','book_collect',
                           'opening','receive','opening_ar','opening_ap','payment','collection')
           AND amount_posted<>d.total)
       OR (d.operation='order' AND amount_posted<>0) THEN
        RAISE EXCEPTION 'Journal does not support the document total' USING ERRCODE='23514';
    END IF;
    IF stock_change<>coalesce((SELECT sum(value) FROM trading_movement WHERE document_id=d.id),0) THEN
        RAISE EXCEPTION 'Stock journal differs from movements' USING ERRCODE='23514';
    END IF;
    IF d.operation='reverse' THEN
        SELECT s.* INTO source_doc FROM trading_document s JOIN trading_postingevent e ON e.document_id=s.id
            WHERE s.id=d.source_id AND s.business_id=d.business_id AND s.branch_id=d.branch_id;
        IF NOT FOUND OR source_doc.operation NOT IN ('journal','expense','income','transfer','book_pay',
                  'book_collect','opening','receive','opening_ar','opening_ap','payment')
           OR d.date<source_doc.date OR d.total<>source_doc.total OR d.currency<>source_doc.currency
           OR d.contact_id IS DISTINCT FROM source_doc.contact_id
           OR d.warehouse_id IS DISTINCT FROM source_doc.warehouse_id
           OR EXISTS (
               SELECT FROM trading_movement WHERE document_id IN (d.id, d.source_id)
               GROUP BY variant_id HAVING sum(qty)<>0 OR sum(value)<>0 OR sum(freight)<>0
           )
           OR EXISTS (
               SELECT FROM (
                   SELECT debit_id AS dr, credit_id AS cr, amount, 1 AS n
                     FROM trading_journaltransfer WHERE document_id=d.id
                   UNION ALL
                   SELECT credit_id, debit_id, amount, -1
                     FROM trading_journaltransfer WHERE document_id=d.source_id
               ) legs GROUP BY dr, cr, amount HAVING sum(n)<>0
           ) THEN
            RAISE EXCEPTION 'Invalid reversing journal' USING ERRCODE='23514';
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER books_validate_post BEFORE INSERT ON trading_postingevent
    FOR EACH ROW EXECUTE FUNCTION books_validate_seal();

CREATE FUNCTION books_require_seal() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NOT EXISTS (SELECT FROM trading_postingevent WHERE document_id=NEW.id) THEN
        RAISE EXCEPTION 'Document must be posted atomically' USING ERRCODE='23514';
    END IF;
    RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER books_require_post AFTER INSERT ON trading_document
    DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION books_require_seal();
"""

REVERSE = """
DROP TRIGGER books_require_post ON trading_document;
DROP FUNCTION books_require_seal();
DROP TRIGGER books_validate_post ON trading_postingevent;
DROP FUNCTION books_validate_seal();
DROP INDEX books_one_reversal;
DROP TRIGGER calendar_period ON accounting_period;
DROP TRIGGER calendar_year ON accounting_fiscalyear;
DROP FUNCTION books_calendar_check();
"""


class Migration(migrations.Migration):
    dependencies = [("accounting", "0002_period_guards")]
    operations = [migrations.RunSQL(FORWARD, REVERSE)]
