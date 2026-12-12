"""English and Bangla copy for the public presentation layer."""

FEATURES = (
    ("point-of-sale", "Point of sale", "বিক্রয়", "Scan a barcode, split the payment and print a receipt from the same screen.", "বারকোড স্ক্যান করুন, একাধিক মাধ্যমে পেমেন্ট নিন ও রসিদ প্রিন্ট করুন।"),
    ("inventory", "Stock & purchasing", "স্টক ও ক্রয়", "Receive a delivery, check supplier dues and follow stock between warehouses.", "পণ্য গ্রহণ করুন, সরবরাহকারীর পাওনা দেখুন ও গুদামের মধ্যে স্থানান্তর অনুসরণ করুন।"),
    ("accounting", "Books & reports", "হিসাব ও রিপোর্ট", "Check daily sales against stock cost and expenses to see profit by branch.", "প্রতিদিনের বিক্রয়, পণ্যের খরচ ও ব্যয় মিলিয়ে শাখার লাভ দেখুন।"),
)
WORKFLOWS = {
    "point-of-sale": (
        ("Open a register shift with the cash in the drawer.", "ড্রয়ারের নগদ টাকা গুনে শিফট খুলুন।"),
        ("Scan each variant. Hold the cart if the customer needs more time.", "প্রতিটি ভ্যারিয়েন্ট স্ক্যান করুন। ক্রেতার সময় লাগলে কার্ট হোল্ড করুন।"),
        ("Record cash and bank payments separately, then print the invoice.", "নগদ ও ব্যাংকের টাকা আলাদা লিখে চালান প্রিন্ট করুন।"),
    ),
    "inventory": (
        ("Order stock from a supplier and select the receiving warehouse.", "সরবরাহকারীকে অর্ডার দিন ও পণ্য গ্রহণের গুদাম বাছুন।"),
        ("Receive only the units delivered. Keep the remaining order open.", "যতটুকু পেয়েছেন ততটুকুই গ্রহণ করুন। বাকিটা অর্ডারে রাখুন।"),
        ("Check the stock ledger and compare the supplier balance with the bill.", "স্টক খতিয়ান দেখুন ও বিলের সাথে সরবরাহকারীর পাওনা মিলিয়ে নিন।"),
    ),
    "accounting": (
        ("Record expenses against the account used for payment.", "যে হিসাব থেকে পেমেন্ট করেছেন সেখানে ব্যয় লিখুন।"),
        ("Match collections to open invoices and review outstanding dues.", "খোলা চালানের সাথে আদায় মিলিয়ে বাকি টাকা দেখুন।"),
        ("Filter profit and loss by period and check individual ledger entries.", "সময় বেছে লাভ-ক্ষতি দেখুন ও খতিয়ানের এন্ট্রি যাচাই করুন।"),
    ),
}

# Keep related links editorial. A guide never grants access to a module.
RELATED = {
    "shoe-store": ("point-of-sale", "inventory"),
    "clothing-store": ("inventory", "point-of-sale"),
    "super-shop": ("point-of-sale", "inventory"),
    "cosmetics-store": ("inventory", "accounting"),
    "electronics-store": ("inventory", "point-of-sale"),
    "wholesale": ("accounting", "inventory"),
}

SOLUTIONS = (
    ("shoe-store", "Shoe stores", "জুতার দোকান", "Give each size and colour its own barcode. Check the matching pair before an exchange.", "প্রতি সাইজ ও রঙের জন্য আলাদা বারকোড দিন। বদলের আগে স্টক দেখুন।"),
    ("clothing-store", "Clothing stores", "পোশাকের দোকান", "Group sizes and colours under one design. Print labels for each variant.", "একই ডিজাইনে সাইজ ও রং রাখুন। প্রতিটির লেবেল প্রিন্ট করুন।"),
    ("super-shop", "Super shops", "সুপার শপ", "Record batches when deliveries arrive and check expiry dates before checkout.", "পণ্য গ্রহণের সময় ব্যাচ লিখুন ও বিক্রির আগে মেয়াদ যাচাই করুন।"),
    ("cosmetics-store", "Cosmetics stores", "প্রসাধনীর দোকান", "Track shades as variants and record expiry dates by batch.", "শেড অনুযায়ী ভ্যারিয়েন্ট রাখুন ও ব্যাচের মেয়াদ লিখুন।"),
    ("electronics-store", "Electronics stores", "ইলেকট্রনিক্স", "Link serial numbers to sales so staff can trace a warranty claim.", "বিক্রয়ের সাথে সিরিয়াল নম্বর রাখুন ও ওয়ারেন্টির দাবি যাচাই করুন।"),
    ("wholesale", "Wholesale", "পাইকারি ব্যবসা", "Check credit limits before a sale and allocate later payments to open invoices.", "বাকিতে বিক্রির আগে সীমা দেখুন। পরে চালান অনুযায়ী টাকা জমা করুন।"),
)
FAQ = (
    ("Can I run multiple branches?", "একাধিক শাখা চালানো যাবে?", "Yes, within your plan limits. Assign staff to their branches and select a branch before trading.", "প্যাকেজের সীমার মধ্যে পারবেন। কর্মীকে শাখা দিন এবং লেনদেনের আগে শাখা নির্বাচন করুন।"),
    ("How do I print receipts?", "রসিদ প্রিন্ট করব কীভাবে?", "Open a posted invoice and choose 58 mm, 80 mm or A4. Test margins on your own printer.", "চালানে ৫৮ মিমি, ৮০ মিমি বা A4 নির্বাচন করুন। প্রিন্টারে মার্জিন যাচাই করুন।"),
    ("What happens after a trial?", "ট্রায়াল শেষে কী হয়?", "Access depends on your plan’s grace, read and export rules. Expiry alone does not delete records.", "প্যাকেজ অনুযায়ী দেখা ও ডাউনলোডের অনুমতি থাকে। মেয়াদ শেষ হলে তথ্য স্বয়ংক্রিয়ভাবে মুছে যায় না।"),
)
PAGES = {
    "features": ("Features", "ফিচার", "Follow a sale from checkout to the ledger.", "বিক্রয় থেকে খতিয়ান পর্যন্ত হিসাব দেখুন।"),
    "solutions": ("Business solutions", "ব্যবসার ধরন", "Choose the workflow closest to your shop. Available tools depend on your package.", "দোকান অনুযায়ী বেছে নিন। সুবিধা প্যাকেজের উপর নির্ভর করে।"),
    "pricing": ("Pricing", "মূল্য", "Compare the billing cycles offered for your business under Subscription and support. Confirm the currency and total before renewal.", "সাবস্ক্রিপশন ও সহায়তা থেকে মেয়াদ দেখে নিন। নবায়নের আগে মুদ্রা ও মোট টাকা যাচাই করুন।"),
    "demo": ("Product tour", "পণ্য পরিচিতি", "Explore the workflow below. This preview cannot change a business or take payments.", "নিচে কাজের ধাপ দেখুন। এখানে লেনদেন হয় না।"),
    "trial": ("Free trial", "বিনামূল্যে ট্রায়াল", "Register your email, follow the password link, sign in and create a business. The configured trial starts at business creation.", "ইমেইল দিয়ে নিবন্ধন করুন, লিংকে পাসওয়ার্ড দিন, লগইন করে ব্যবসা খুলুন। ব্যবসা খোলার সময় ট্রায়াল শুরু হয়।"),
    "about": ("About us", "আমাদের সম্পর্কে", "SmartHisab ERP helps shop owners in Bangladesh record sales, track stock and review accounts in BDT.", "স্মার্টহিসাব ইআরপি বাংলাদেশের দোকানে বিক্রয়, স্টক ও টাকার হিসাব রাখতে সহায়তা করে।"),
    "contact": ("Contact & support", "যোগাযোগ ও সহায়তা", "Business owners can sign in, select a business and open a ticket under Subscription and support. Never include passwords or payment PINs.", "মালিক লগইন করে ব্যবসা নির্বাচন করুন। সাবস্ক্রিপশন ও সহায়তায় টিকিট খুলুন। পাসওয়ার্ড বা পিন লিখবেন না।"),
    "faq": ("Frequently asked questions", "সাধারণ প্রশ্ন", "", ""),
    "help": ("Help center", "সহায়তা কেন্দ্র", "Select a business and branch. Add a product, receive stock, then open a register shift in Point of sale.", "ব্যবসা ও শাখা বাছুন। পণ্য যোগ করে স্টক নিন, এরপর বিক্রয় শিফট খুলুন।"),
    "blog": ("Shop notes", "দোকানের টিপস", "Before closing the till, separate cash from bank payments. Count the drawer and compare it with the shift’s expected cash. Record the actual count even if it differs.", "শিফট শেষে নগদ ও ব্যাংক আলাদা করুন। ড্রয়ারের টাকা গুনে প্রত্যাশিত টাকার সাথে মিলান। অমিল হলেও আসল পরিমাণ লিখুন।"),
    "privacy": ("Privacy policy", "গোপনীয়তা নীতি", "Account email is used for access and password recovery. Before launch specify processors, contact details and data rights.", "প্রবেশ ও পাসওয়ার্ড ফেরাতে ইমেইল লাগে। প্রকাশের আগে সেবা প্রদানকারী, যোগাযোগ ও তথ্যের অধিকার উল্লেখ করতে হবে।"),
    "terms": ("Terms and conditions", "শর্তাবলি", "Access depends on the subscription and assigned permissions. Service obligations and dispute terms await review.", "প্যাকেজ ও অনুমতি অনুযায়ী প্রবেশাধিকার নির্ধারিত। সেবার দায় ও বিরোধ নিষ্পত্তির শর্ত পর্যালোচনাধীন।"),
    "refund": ("Refund policy", "ফেরত নীতি", "Send billing questions through a support ticket with the invoice number. Eligibility and timelines await approval.", "চালান নম্বরসহ টিকিট খুলুন। ফেরতের যোগ্যতা ও সময়সীমা অনুমোদনের অপেক্ষায়।"),
    "retention": ("Data retention policy", "তথ্য সংরক্ষণ নীতি", "Subscription expiry does not erase records. Retention periods and deletion procedures await review.", "মেয়াদ শেষ হলে তথ্য মুছে যায় না। তথ্য রাখার সময় ও মুছে ফেলার পদ্ধতি পর্যালোচনাধীন।"),
}
