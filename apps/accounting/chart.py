from apps.trading.models import ControlAccount
from apps.trading.services import ACCOUNTS

# Reserved codes stay stable when new system accounts are introduced.
WALLETS = {"bkash": "bKash wallet", "nagad": "Nagad wallet"}
CODES = {"Card clearing":"1040", "Card fees":"5330",
         "bKash wallet":"1020", "Nagad wallet":"1030", "Wallet fees":"5320",
         "Payroll expense":"5310", "Payroll deductions payable":"2230", "Production clearing":"1320",
         "Cash":"1000","Bank":"1010","Receivables":"1100","Stock":"1200",
         "Stock in transit":"1210","Quarantine":"1220","Supplier credit":"1300",
         "Input VAT":"1350","Return clearing":"1310","Payables":"2000","Output tax":"2100","Store credit":"2200",
         "Opening equity":"3000","Sales":"4000","Stock gain":"4100","Cost of goods sold":"5000",
         "Stock loss":"5100","Purchase variance":"5200","Gift card liability":"2210",
         "Commission payable":"2220","Commission expense":"5210","Loyalty rewards":"5220"}
KINDS = ("asset","liability","equity","income","expense")
FLOWS = ("operating","investing","financing")
TENDER = ("Cash","Bank")
LIQUID = (*TENDER, *WALLETS.values())


def chart(business):
    rows = {name: {"name":name,"code":code,"kind":ACCOUNTS[name],"active":True,
                   "flow":"financing" if name=="Opening equity" else "operating"}
            for name,code in CODES.items()}
    for account in ControlAccount.objects.filter(business=business,accountdetail__isnull=False).select_related("accountdetail"):
        detail = account.accountdetail
        rows[account.name] = dict(name=account.name,code=detail.code,kind=account.kind,
                                  active=detail.active,flow=detail.flow)
    return rows
