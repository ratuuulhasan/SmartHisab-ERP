from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("accounting", "0004_monthly_expenses")]
    operations = [migrations.RunSQL("""
        ALTER TABLE accounting_expenseschedule
            ADD CONSTRAINT monthly_branch_scope FOREIGN KEY (business_id, branch_id)
                REFERENCES tenants_branch (business_id, id),
            ADD CONSTRAINT monthly_category_scope FOREIGN KEY (business_id, category_id)
                REFERENCES trading_controlaccount (business_id, id);
        ALTER TABLE accounting_expensedraft
            ADD CONSTRAINT monthly_schedule_scope FOREIGN KEY (business_id, schedule_id)
                REFERENCES accounting_expenseschedule (business_id, id),
            ADD CONSTRAINT monthly_document_scope FOREIGN KEY (business_id, document_id)
                REFERENCES trading_document (business_id, id);
        CREATE TRIGGER monthly_decision_fixed BEFORE UPDATE OR DELETE ON accounting_expensedraft
            FOR EACH ROW WHEN (OLD.decided_at IS NOT NULL) EXECUTE FUNCTION trade_immutable();
        CREATE TRIGGER monthly_identity_fixed BEFORE UPDATE OF business_id, schedule_id, due, key
            ON accounting_expensedraft FOR EACH ROW EXECUTE FUNCTION trade_immutable();
        CREATE TRIGGER monthly_terms_fixed BEFORE UPDATE OF business_id, branch_id, category_id, label, estimate
            ON accounting_expenseschedule FOR EACH ROW EXECUTE FUNCTION trade_immutable();
    """, """
        DROP TRIGGER monthly_terms_fixed ON accounting_expenseschedule;
        DROP TRIGGER monthly_identity_fixed ON accounting_expensedraft;
        DROP TRIGGER monthly_decision_fixed ON accounting_expensedraft;
        ALTER TABLE accounting_expensedraft DROP CONSTRAINT monthly_document_scope,
            DROP CONSTRAINT monthly_schedule_scope;
        ALTER TABLE accounting_expenseschedule DROP CONSTRAINT monthly_category_scope,
            DROP CONSTRAINT monthly_branch_scope;
    """)]
