from django.db import migrations
from django.db.models import Q


def check_chart(apps,editor):
    detail = apps.get_model("accounting","AccountDetail")
    if detail.objects.filter(Q(code__in=["2210","2220","5210","5220"]) |
            Q(account__name__in=["Gift card liability","Commission payable","Commission expense","Loyalty rewards"])).exists():
        raise RuntimeError("A custom chart account conflicts with a Phase 09 reserved account. Review the chart before upgrading.")


TABLES = "benefit commissionrule consentevent customergroup delivery followup giftcard lead listing messagetemplate profile promotion publication rewardrule".split()
LOCAL = {"benefit":{"source":"benefit","profile":"profile","card":"giftcard"},
         "consentevent":{"profile":"profile"},"delivery":{"profile":"profile","template":"messagetemplate"},
         "followup":{"lead":"lead"},"profile":{"group":"customergroup"},"promotion":{"group":"customergroup"}}
EXTERNAL = {"benefit":{"document":"trading_document","member":"tenants_membership"},
            "commissionrule":{"member":"tenants_membership"},"profile":{"contact":"trading_contact"},
            "lead":{"contact":"trading_contact"},"listing":{"variant":"catalogue_variant"}}
sql = []
undo = []


def constraint(table,name,definition):
    sql.append(f"ALTER TABLE engagement_{table} ADD CONSTRAINT {name} {definition}")
    undo.append(f"ALTER TABLE engagement_{table} DROP CONSTRAINT {name}")


for t in TABLES:
    constraint(t,"crm_branch_scope","FOREIGN KEY (business_id,branch_id) REFERENCES tenants_branch(business_id,id)")
for t in sorted({t for fields in LOCAL.values() for t in fields.values()}):
    constraint(t,f"crm_{t}_branch_id","UNIQUE (branch_id,id)")
for t,fields in LOCAL.items():
    for field,parent in fields.items():
        constraint(t,f"crm_{field}_scope",f"FOREIGN KEY (branch_id,{field}_id) REFERENCES engagement_{parent}(branch_id,id)")
for t,fields in EXTERNAL.items():
    for field,parent in fields.items():
        constraint(t,f"crm_{field}_scope",f"FOREIGN KEY (business_id,{field}_id) REFERENCES {parent}(business_id,id)")
constraint("benefit","crm_benefit_document_branch","FOREIGN KEY (branch_id,document_id) REFERENCES trading_document(branch_id,id)")
for t in ("benefit","consentevent","giftcard","messagetemplate"):
    sql.append(f"CREATE TRIGGER crm_fixed BEFORE UPDATE OR DELETE ON engagement_{t} FOR EACH ROW EXECUTE FUNCTION trade_immutable()")
    undo.append(f"DROP TRIGGER crm_fixed ON engagement_{t}")
sql.append("CREATE TRIGGER crm_before_seal BEFORE INSERT ON engagement_benefit FOR EACH ROW EXECUTE FUNCTION trade_sealed()")
undo.append("DROP TRIGGER crm_before_seal ON engagement_benefit")


class Migration(migrations.Migration):
    dependencies = [("engagement","0001_initial"),("accounting","0002_period_guards")]
    operations = [migrations.RunPython(check_chart,migrations.RunPython.noop),migrations.RunSQL(sql,list(reversed(undo)))]
