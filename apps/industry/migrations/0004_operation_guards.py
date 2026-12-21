"""Protect branch ownership, production history and payroll approval transitions."""
from django.db import migrations

SQL = """
DO $$ BEGIN
    IF EXISTS (SELECT FROM accounting_accountdetail a JOIN trading_controlaccount c ON c.id=a.account_id
               WHERE a.code IN ('5310','2230','1320') OR lower(c.name) IN
               ('payroll expense','payroll deductions payable','production clearing')) THEN
        RAISE EXCEPTION 'Resolve existing custom payroll or production account collisions first';
    END IF;
END $$;

CREATE FUNCTION industry_scope_check() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_TABLE_NAME='industry_employee' THEN
        IF NOT EXISTS (SELECT FROM tenants_branch b JOIN tenants_membership m ON m.business_id=b.business_id
                       WHERE b.id=NEW.branch_id AND m.id=NEW.member_id)
           OR (TG_OP='UPDATE' AND (NEW.member_id,NEW.branch_id)<>(OLD.member_id,OLD.branch_id)) THEN
            RAISE EXCEPTION 'Invalid employee scope' USING ERRCODE='23514';
        END IF;
    ELSIF TG_TABLE_NAME='industry_recipe' THEN
        IF NOT EXISTS (SELECT FROM tenants_branch b JOIN catalogue_variant v ON v.business_id=b.business_id
                       WHERE b.id=NEW.branch_id AND v.id=NEW.output_id)
           OR NEW.materials='{}' OR EXISTS (
               SELECT FROM jsonb_object_keys(NEW.materials) AS k(id)
               WHERE NOT EXISTS (SELECT FROM tenants_branch b JOIN catalogue_variant v ON v.business_id=b.business_id
                      WHERE b.id=NEW.branch_id AND v.id::text=k.id AND v.id<>NEW.output_id)) THEN
            RAISE EXCEPTION 'Invalid material scope' USING ERRCODE='23514';
        END IF;
    ELSE
        IF NEW.units<=0 OR NOT EXISTS (
            SELECT FROM industry_recipe r JOIN trading_document d ON d.branch_id=r.branch_id
            JOIN trading_movement m ON m.document_id=d.id AND m.variant_id=r.output_id
            JOIN trading_postingevent p ON p.document_id=d.id
            WHERE r.id=NEW.recipe_id AND d.id=NEW.document_id AND d.operation='manufacture'
                  AND m.qty=NEW.units AND m.value=d.total) THEN
            RAISE EXCEPTION 'Invalid production run' USING ERRCODE='23514';
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER staff_scope BEFORE INSERT OR UPDATE ON industry_employee FOR EACH ROW EXECUTE FUNCTION industry_scope_check();
CREATE TRIGGER recipe_scope BEFORE INSERT ON industry_recipe FOR EACH ROW EXECUTE FUNCTION industry_scope_check();
CREATE TRIGGER run_scope BEFORE INSERT ON industry_productionrun FOR EACH ROW EXECUTE FUNCTION industry_scope_check();
CREATE TRIGGER fixed_recipe BEFORE UPDATE OR DELETE ON industry_recipe FOR EACH ROW EXECUTE FUNCTION trade_immutable();
CREATE TRIGGER fixed_run BEFORE UPDATE OR DELETE ON industry_productionrun FOR EACH ROW EXECUTE FUNCTION trade_immutable();

CREATE FUNCTION industry_pay_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE employee_user bigint;
BEGIN
    IF TG_OP='DELETE' OR NEW.tender NOT IN ('Bank','Cash') OR extract(day from NEW.month)<>1 THEN
        RAISE EXCEPTION 'Invalid payroll submission' USING ERRCODE='23514';
    END IF;
    SELECT m.user_id INTO STRICT employee_user FROM industry_employee e
        JOIN tenants_membership m ON m.id=e.member_id WHERE e.id=NEW.employee_id;
    IF employee_user IN (NEW.maker_id,NEW.first_id,NEW.second_id,NEW.rejected_by_id) THEN
        RAISE EXCEPTION 'Self approval is prohibited' USING ERRCODE='23514';
    END IF;
    IF TG_OP='INSERT' THEN
        IF NEW.first_id IS NOT NULL OR NEW.payment_id IS NOT NULL OR NEW.rejected_by_id IS NOT NULL THEN
            RAISE EXCEPTION 'Payroll starts unapproved' USING ERRCODE='23514';
        END IF;
    ELSE
        IF OLD.payment_id IS NOT NULL OR OLD.rejected_by_id IS NOT NULL
           OR (to_jsonb(NEW)-ARRAY['first_id','second_id','rejected_by_id','payment_id'])
              <> (to_jsonb(OLD)-ARRAY['first_id','second_id','rejected_by_id','payment_id'])
           OR (OLD.first_id IS NOT NULL AND NEW.first_id IS DISTINCT FROM OLD.first_id)
           OR (NEW.payment_id IS NOT NULL AND OLD.first_id IS NULL) THEN
            RAISE EXCEPTION 'Payroll decision or amount is immutable' USING ERRCODE='23514';
        END IF;
        IF NEW.payment_id IS NOT NULL AND NOT EXISTS (
            SELECT FROM trading_document d JOIN industry_employee e ON e.branch_id=d.branch_id
                JOIN trading_postingevent p ON p.document_id=d.id
            WHERE e.id=NEW.employee_id AND d.id=NEW.payment_id AND d.operation='payroll'
                AND d.actor_id=NEW.second_id AND d.total=NEW.salary+NEW.allowance) THEN
            RAISE EXCEPTION 'Missing payroll journal' USING ERRCODE='23514';
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER staff_pay BEFORE INSERT OR UPDATE OR DELETE ON industry_payroll
FOR EACH ROW EXECUTE FUNCTION industry_pay_guard();
"""

UNDO = """
DROP TRIGGER staff_pay ON industry_payroll;
DROP FUNCTION industry_pay_guard();
DROP TRIGGER fixed_run ON industry_productionrun;
DROP TRIGGER fixed_recipe ON industry_recipe;
DROP TRIGGER run_scope ON industry_productionrun;
DROP TRIGGER recipe_scope ON industry_recipe;
DROP TRIGGER staff_scope ON industry_employee;
DROP FUNCTION industry_scope_check();
"""


class Migration(migrations.Migration):
    dependencies = [("industry","0003_staff_and_production"), ("accounting","0003_posting_controls")]
    operations = [migrations.RunSQL(SQL, UNDO)]
