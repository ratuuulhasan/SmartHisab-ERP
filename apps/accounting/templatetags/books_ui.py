from django import template
from django.utils.translation import get_language

register = template.Library()
# Translate interface labels only. Product names, account names and customer data remain verbatim.
BN = {
    "Business dashboard":"ব্যবসার ড্যাশবোর্ড","Summary":"সারাংশ","Metric":"সূচক","BDT":"টাকা",
    "Net sales":"নিট বিক্রয়","Net purchases":"নিট ক্রয়","Net profit":"নিট মুনাফা","Closing stock value":"সমাপনী মজুত মূল্য",
    "Sales and purchases":"বিক্রয় ও ক্রয়","Stock by item":"পণ্যভিত্তিক মজুত","Date":"তারিখ","Warehouse":"গুদাম",
    "SKU":"এসকেইউ","Product":"পণ্য","Quantity":"পরিমাণ","Stock value":"মজুত মূল্য","Trial balance":"রেওয়ামিল",
    "Profit and loss":"লাভ-ক্ষতি","Balance sheet":"আর্থিক অবস্থার বিবরণী","Cash flow":"নগদ প্রবাহ",
    "General ledger":"সাধারণ খতিয়ান","Customer and supplier subledgers":"ক্রেতা ও সরবরাহকারীর খতিয়ান",
    "Output tax":"বিক্রয়ের কর","Bank reconciliation":"ব্যাংক সমন্বয়","Chart of accounts":"হিসাব তালিকা",
    "Inventory reconciliation":"মজুত সমন্বয়","Start":"শুরুর তারিখ","End":"শেষ তারিখ","Account":"হিসাব",
    "Contact":"যোগাযোগ","All branches":"সব শাখা","Branch":"শাখা","Active branch":"বর্তমান শাখা",
    "Apply filters":"ফিল্টার প্রয়োগ","Financial statements":"আর্থিক বিবরণী","No matching postings.":"এই সময়ে কোনো লেনদেন নেই।",
    "Accounting actions":"হিসাবের কার্যক্রম","Fiscal periods":"হিসাবকাল","Locked":"বন্ধ","Open":"খোলা",
    "Year closed":"বছর বন্ধ","Previous":"আগের পাতা","Next":"পরের পাতা","Page":"পাতা","of":"এর মধ্যে",
    "Export":"রপ্তানি","Print":"প্রিন্ট","Skip to content":"মূল অংশে যান","Workspace":"কর্মক্ষেত্র","Sign out":"সাইন আউট",
    "Language":"ভাষা","Apply":"প্রয়োগ","Platform":"প্ল্যাটফর্ম","Financial books":"আর্থিক হিসাব",
    "Product catalogue":"পণ্য তালিকা","Stock and purchasing":"মজুত ও ক্রয়","Point of sale":"বিক্রয় কেন্দ্র",
    "Returns and stock control":"ফেরত ও মজুত নিয়ন্ত্রণ","Product import templates":"পণ্য আমদানির টেমপ্লেট",
    "Download CSV":"সিএসভি ডাউনলোড","Download Excel":"এক্সেল ডাউনলোড","Validate rows":"সারি যাচাই",
    "Validation results":"যাচাইয়ের ফল","Import history":"আমদানির ইতিহাস","Apply import":"আমদানি সম্পন্ন করুন",
    "Row":"সারি","Valid":"সঠিক","ready":"প্রস্তুত","applied":"সম্পন্ন","invalid":"ত্রুটিপূর্ণ",
    "Rows":"সারি","Status":"অবস্থা","File":"ফাইল","Chart":"হিসাব তালিকা","Opening":"প্রারম্ভিক","Closing":"সমাপনী",
    "Assets":"সম্পদ","Liabilities and equity":"দায় ও মূলধন","Debits":"ডেবিট","Credits":"ক্রেডিট",
    "Closing Dr":"সমাপনী ডেবিট","Closing Cr":"সমাপনী ক্রেডিট","Opening (Dr − Cr)":"প্রারম্ভিক (ডেবিট − ক্রেডিট)",
    "Recognized results":"স্বীকৃত আয় ও ব্যয়","Class":"শ্রেণি","Income / (expense)":"আয় / (ব্যয়)",
    "Cash and bank":"নগদ ও ব্যাংক","Classification":"শ্রেণিবিন্যাস","All postings":"সব লেনদেন",
    "Document":"নথি","Operation":"কার্যক্রম","Reason":"কারণ","Debit":"ডেবিট","Credit":"ক্রেডিট",
    "Balance (Dr − Cr)":"জের (ডেবিট − ক্রেডিট)","All accounts":"সব হিসাব","All contacts":"সব যোগাযোগ",
    "Stock on hand":"হাতে মজুত","Inventory control":"মজুত নিয়ন্ত্রণ","Movement value":"চলাচলের মূল্য",
    "Stock ledger":"মজুত খতিয়ান","Difference":"পার্থক্য","Output tax payable":"প্রদেয় বিক্রয় কর",
    "Open items versus control accounts":"বকেয়া ও নিয়ন্ত্রণ হিসাব","Unmatched bank entries":"অসমন্বিত ব্যাংক লেনদেন",
    "Reconciliation as of end date":"শেষ তারিখের সমন্বয়","Final statements":"চূড়ান্ত বিবরণী","Cleared entries":"সমন্বিত লেনদেন",
    "Validate a template":"টেমপ্লেট যাচাই","Dark theme":"গাঢ় থিম","Sales and purchases by posting date":"তারিখভিত্তিক বিক্রয় ও ক্রয়",
    "Choose a business":"ব্যবসা নির্বাচন করুন","Business":"ব্যবসা","Choose business":"ব্যবসা নির্বাচন","Open business":"ব্যবসা খুলুন",
    "Create business":"ব্যবসা তৈরি করুন","Branches":"শাখাসমূহ","Choose branch":"শাখা নির্বাচন","Open branch":"শাখা খুলুন",
}


@register.filter
def ui(value):
    if get_language()=="bn":
        return BN.get(str(value),value)
    return value
