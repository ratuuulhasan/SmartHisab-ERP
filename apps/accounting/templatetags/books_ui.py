from django import template
from django.utils.translation import get_language

register = template.Library()
# Translate interface labels only. Product names, account names and customer data remain verbatim.
BN = {
    "Assigned warehouses only":"শুধু অনুমোদিত গুদাম",
    "Industry operations":"ব্যবসার ধরনভিত্তিক কাজ", "Business type and modules":"ব্যবসার ধরন ও মডিউল",
    "Configure variant tracking":"ভ্যারিয়েন্ট ট্র্যাকিং সেটিংস", "Open warranty or repair case":"ওয়ারেন্টি বা মেরামতের আবেদন",
    "Update service case":"সার্ভিসের অবস্থা হালনাগাদ", "Create table":"টেবিল তৈরি", "Open kitchen ticket":"কিচেন টিকিট খুলুন",
    "Add menu item":"মেনুর পদ যোগ করুন", "Send to kitchen":"রান্নাঘরে পাঠান", "Mark served":"পরিবেশিত হিসেবে চিহ্নিত করুন",
    "Cancel ticket":"টিকিট বাতিল", "Settle table at POS":"পিওএসে টেবিলের বিল নিন", "Tracked variants":"ট্র্যাকিং চালু ভ্যারিয়েন্ট",
    "Expired or due within 30 days":"মেয়াদ শেষ হয়েছে অথবা ৩০ দিনের মধ্যে শেষ হবে",
    "Integrations":"ইন্টিগ্রেশন", "Provider integrations":"প্রোভাইডার ইন্টিগ্রেশন",
    "Local simulation. Payments and shipments are recorded for reconciliation.":"স্থানীয় সিমুলেশন। পেমেন্ট ও চালানের তথ্য মিলিয়ে দেখার জন্য সংরক্ষিত হয়।",
    "Connections":"সংযোগ", "Recent jobs":"সাম্প্রতিক কাজ", "Recent mappings":"সাম্প্রতিক সংযুক্ত রেকর্ড",
    "Last synchronized values":"সর্বশেষ সিঙ্ক করা তথ্য", "Current simulated provider values":"সিমুলেটেড প্রোভাইডারের বর্তমান তথ্য",
    "Accept reviewed baseline":"পর্যালোচিত তথ্য গ্রহণ করুন", "Submit":"জমা দিন",
    "Customer engagement":"গ্রাহক ব্যবস্থাপনা","Customer group":"গ্রাহক গোষ্ঠী","Customer profiles":"গ্রাহক প্রোফাইল",
    "Customer profile and consent":"গ্রাহক প্রোফাইল ও সম্মতি","Create or update lead":"সম্ভাব্য ক্রেতার তথ্য",
    "Plan follow-up":"ফলো-আপ নির্ধারণ","Complete follow-up":"ফলো-আপ সম্পন্ন করুন","Leads":"সম্ভাব্য ক্রেতা",
    "Follow-ups":"ফলো-আপ","Loyalty rule":"পয়েন্টের নিয়ম","Promotion":"প্রচারমূলক ছাড়","Promotions":"প্রচারমূলক ছাড়",
    "Issue paid gift card":"মূল্য গ্রহণ করে গিফট কার্ড দিন","Convert gift card to store credit":"গিফট কার্ড থেকে স্টোর ক্রেডিট",
    "Convert points to store credit":"পয়েন্ট থেকে স্টোর ক্রেডিট","Employee commission rule":"কর্মীর কমিশনের নিয়ম",
    "Commission rules":"কমিশনের নিয়ম","Commission ledger":"কমিশন খতিয়ান","Customer reward ledger":"পুরস্কারের খতিয়ান",
    "Create notification template":"বার্তার টেমপ্লেট তৈরি","Schedule notification or reminder":"বার্তা পাঠানোর সময় নির্ধারণ",
    "Notification history":"বার্তার ইতিহাস","Public catalogue settings":"প্রকাশ্য ক্যাটালগের সেটিংস",
    "Public catalogue item":"প্রকাশ্য ক্যাটালগের পণ্য","Public catalogue":"প্রকাশ্য ক্যাটালগ","Catalogue listings":"ক্যাটালগের তালিকা",
    "Public catalogue QR code":"প্রকাশ্য ক্যাটালগের কিউআর কোড","Gift card issued":"গিফট কার্ড দেওয়া হয়েছে",
    "Give this code privately to the recipient":"এই কোডটি ব্যক্তিগতভাবে প্রাপককে দিন","Customer wallet":"গ্রাহকের ওয়ালেট",
    "View balance":"ব্যালেন্স দেখুন","Points":"পয়েন্ট","Store credit":"স্টোর ক্রেডিট","Points per 100 BDT":"প্রতি ১০০ টাকায় পয়েন্ট",
    "BDT per point":"প্রতি পয়েন্টের মূল্য","No published items":"প্রকাশিত পণ্য নেই","Notification preference":"বার্তার পছন্দ",
    "Unsubscribe":"সদস্যতা বাতিল করুন","Unsubscribed":"বার্তা গ্রহণের সম্মতি প্রত্যাহার করা হয়েছে",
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
