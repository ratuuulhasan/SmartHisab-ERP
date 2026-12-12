from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("industry", "0001_initial")]
    operations = [migrations.RunSQL("""
        ALTER TABLE industry_identity ADD CONSTRAINT industry_identity_scope FOREIGN KEY (business_id,variant_id)
            REFERENCES catalogue_variant(business_id,id);
        ALTER TABLE industry_servicecase ADD CONSTRAINT industry_case_branch FOREIGN KEY (branch_id,sale_id)
            REFERENCES trading_document(branch_id,id);
        CREATE FUNCTION industry_case_unit() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF NOT EXISTS (SELECT FROM industry_trace t JOIN trading_document d ON d.id=t.document_id
                JOIN industry_identity i ON i.id=t.identity_id WHERE t.document_id=NEW.sale_id
                AND i.id=NEW.identity_id AND i.unique_unit AND d.operation='sale' AND t.delta=-1) THEN
                RAISE EXCEPTION 'Case requires original sold unit' USING ERRCODE='23514';
            END IF;
            RETURN NEW;
        END $$;
        CREATE TRIGGER industry_case_unit BEFORE INSERT OR UPDATE ON industry_servicecase FOR EACH ROW EXECUTE FUNCTION industry_case_unit();
        CREATE FUNCTION industry_menu_scope() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF NOT EXISTS (SELECT FROM industry_ticket k JOIN industry_diningtable t ON t.id=k.table_id
                JOIN tenants_branch b ON b.id=t.branch_id JOIN catalogue_variant v ON v.business_id=b.business_id
                WHERE k.id=NEW.ticket_id AND k.state='open' AND v.id=NEW.variant_id AND NEW.qty>0) THEN
                RAISE EXCEPTION 'Invalid menu item or kitchen ticket' USING ERRCODE='23514';
            END IF;
            RETURN NEW;
        END $$;
        CREATE TRIGGER industry_menu_scope BEFORE INSERT ON industry_ticketline FOR EACH ROW EXECUTE FUNCTION industry_menu_scope();
        CREATE TRIGGER industry_line_fixed BEFORE UPDATE OR DELETE ON industry_ticketline FOR EACH ROW EXECUTE FUNCTION trade_immutable();
        CREATE FUNCTION industry_trace_scope() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF NOT EXISTS (SELECT FROM industry_identity i JOIN trading_document d ON d.business_id=i.business_id
                WHERE i.id=NEW.identity_id AND d.id=NEW.document_id AND
                ((NEW.movement_id IS NULL AND d.operation='sale_return' AND NEW.delta=0 AND NEW.returned>0) OR
                EXISTS (SELECT FROM trading_movement m WHERE m.id=NEW.movement_id AND m.document_id=d.id
                    AND m.variant_id=i.variant_id AND sign(m.qty)=sign(NEW.delta)))) THEN
                RAISE EXCEPTION 'Invalid trace ownership or movement' USING ERRCODE='23514';
            END IF;
            RETURN NEW;
        END $$;
        CREATE FUNCTION industry_trace_total() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF EXISTS (SELECT FROM trading_movement m JOIN industry_tracking r ON r.variant_id=m.variant_id
                WHERE m.document_id=NEW.document_id AND m.qty<>(SELECT COALESCE(sum(t.delta),0)
                FROM industry_trace t WHERE t.movement_id=m.id)) THEN
                RAISE EXCEPTION 'Tracked stock allocations do not reconcile' USING ERRCODE='23514';
            END IF;
            RETURN NEW;
        END $$;
        CREATE TRIGGER industry_trace_total BEFORE INSERT ON trading_postingevent FOR EACH ROW EXECUTE FUNCTION industry_trace_total();
        CREATE TRIGGER industry_trace_scope BEFORE INSERT ON industry_trace FOR EACH ROW EXECUTE FUNCTION industry_trace_scope();
        CREATE TRIGGER industry_seal BEFORE INSERT ON industry_trace FOR EACH ROW EXECUTE FUNCTION trade_sealed();
        CREATE TRIGGER industry_trace_fixed BEFORE UPDATE OR DELETE ON industry_trace FOR EACH ROW EXECUTE FUNCTION trade_immutable();
        CREATE TRIGGER industry_identity_fixed BEFORE UPDATE OR DELETE ON industry_identity FOR EACH ROW EXECUTE FUNCTION trade_immutable();
        CREATE TRIGGER industry_case_fixed BEFORE UPDATE OR DELETE ON industry_caseevent FOR EACH ROW EXECUTE FUNCTION trade_immutable();
        CREATE TRIGGER industry_command_fixed BEFORE UPDATE OR DELETE ON industry_commandlog FOR EACH ROW EXECUTE FUNCTION trade_immutable();
    """, """
        DROP TRIGGER industry_command_fixed ON industry_commandlog;
        DROP TRIGGER industry_case_fixed ON industry_caseevent;
        DROP TRIGGER industry_identity_fixed ON industry_identity;
        DROP TRIGGER industry_trace_fixed ON industry_trace;
        DROP TRIGGER industry_seal ON industry_trace;
        DROP TRIGGER industry_trace_scope ON industry_trace;
        DROP TRIGGER industry_trace_total ON trading_postingevent;
        DROP TRIGGER industry_line_fixed ON industry_ticketline;
        DROP TRIGGER industry_menu_scope ON industry_ticketline;
        DROP FUNCTION industry_menu_scope();
        DROP TRIGGER industry_case_unit ON industry_servicecase;
        DROP FUNCTION industry_case_unit();
        ALTER TABLE industry_servicecase DROP CONSTRAINT industry_case_branch;
        DROP FUNCTION industry_trace_total();
        DROP FUNCTION industry_trace_scope();
        ALTER TABLE industry_identity DROP CONSTRAINT industry_identity_scope;
    """)]
