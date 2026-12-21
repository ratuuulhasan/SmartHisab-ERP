from django.conf import settings
from django.db import models


class Business(models.Model):
    name = models.CharField(max_length=120)
    active = models.BooleanField(default=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)


class Owned(models.Model):
    business = models.ForeignKey(Business, on_delete=models.CASCADE)

    class Meta:
        abstract = True
        constraints = [models.UniqueConstraint(fields=["business", "id"], name="%(class)s_scope_id")]


class NamedRecord(Owned):
    name = models.CharField(max_length=120)

    class Meta(Owned.Meta):
        abstract = True
        constraints = [*Owned.Meta.constraints,
                       models.UniqueConstraint(fields=["business", "name"], name="%(class)s_scope_name")]

    def __str__(self):
        return self.name


class Branch(NamedRecord):
    pass


class Warehouse(NamedRecord):
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT)


class Grant(models.TextChoices):
    INDUSTRY_SETUP = "industry.setup", "Configure industry extensions"
    INDUSTRY_TRACE = "industry.trace", "Read tracked stock histories"
    INDUSTRY_SERVICE = "industry.service", "Handle warranty and repair cases"
    INDUSTRY_DINING = "industry.dining", "Manage tables and kitchen orders"
    INTEGRATIONS = "integrations.manage", "Manage branch integrations and reconciliation"
    CRM_MANAGE = "crm.manage", "Manage customer profiles, consent and leads"
    REWARDS_MANAGE = "rewards.manage", "Configure rewards and promotions"
    REWARDS_POST = "rewards.post", "Issue gift cards and redeem rewards"
    COMMISSIONS_MANAGE = "commissions.manage", "Manage employee commissions"
    MESSAGING_SEND = "messaging.send", "Manage templates and schedule messages"
    PUBLIC_PUBLISH = "public_catalogue.publish", "Publish public catalogue fields"
    BOOK_VIEW = "books.view", "Read branch books and reports"
    BOOK_EXPORT = "books.export", "Download and print financial reports"
    BOOK_POST = "books.post", "Post and reverse accounting entries"
    BOOK_BANK = "books.bank", "Reconcile branch bank statements"
    CORRECT_REQUEST = "correct.request", "Request stock changes and returns"
    CORRECT_APPROVE = "correct.approve", "Approve or reject stock changes and returns"
    CORRECT_POST = "correct.post", "Post approved returns, dispatch and receive stock"
    POS_PRINT = "pos.print", "View and print own POS receipts"
    POS_SELL = "pos.sell", "Operate own shift and issue sales"
    POS_REVIEW = "pos.review", "Review other cashiers' shift variances"
    POS_SETUP = "pos.setup", "Configure registers and product tax"
    POS_DISCOUNT = "pos.discount", "Apply sales discounts"
    POS_CREDIT = "pos.credit", "Sell on customer credit"
    TRADE_VIEW = "trade.view", "Read branch stock, costs and contact ledgers"
    CONTACT_EDIT = "contact.edit", "Maintain business contacts and credit limits"
    STOCK_OPEN = "stock.open", "Post opening stock and contact balances"
    PURCHASE_ORDER = "purchase.order", "Place purchase orders"
    PURCHASE_RECEIVE = "purchase.receive", "Receive purchase orders"
    PURCHASE_PAY = "purchase.pay", "Record supplier payments"
    TRADE_REVERSE = "trade.reverse", "Reverse stock and payable postings"
    PRODUCT_VIEW = "product.view", "View products and selling prices"
    PRODUCT_EDIT = "product.edit", "Manage products and catalogue settings"
    PRODUCT_COST = "product.cost", "View and maintain purchase costs"
    PRODUCT_PRICE = "product.price", "Manage selling price rules"
    PRODUCT_LABEL = "product.label", "Print product labels"
    PRODUCT_IMPORT = "product.import", "Download and validate import templates"
    BRANCH_CREATE = "branch.create", "Create branches"
    BRANCH_EDIT = "branch.edit", "Rename assigned branches"
    WORKFORCE = "workforce.manage", "Manage employees, targets and attendance"
    PAY_PREPARE = "payroll.prepare", "Prepare monthly payroll"
    PAY_APPROVE = "payroll.approve", "Review and approve payroll"
    PRODUCTION = "manufacturing.post", "Define recipes and post production"
    WAREHOUSE_VIEW = "warehouse.view", "View warehouses"
    WAREHOUSE_CREATE = "warehouse.create", "Create warehouses"
    WAREHOUSE_EDIT = "warehouse.edit", "Rename warehouses"


class Role(NamedRecord):
    grants = models.JSONField(default=list, blank=True)


class Membership(Owned):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    role = models.ForeignKey(Role, on_delete=models.PROTECT, null=True)
    active = models.BooleanField(default=True)

    class Meta(Owned.Meta):
        constraints = [*Owned.Meta.constraints,
                       models.UniqueConstraint(fields=["business", "user"], name="membership_business_user")]


class BranchAccess(Owned):
    membership = models.ForeignKey(Membership, on_delete=models.CASCADE)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["membership", "branch"], name="branch_access_once")]


class WarehouseAccess(Owned):
    assignment = models.ForeignKey(BranchAccess, on_delete=models.CASCADE)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["assignment", "warehouse"], name="warehouse_access_once")]


class AccessEvent(models.Model):
    business = models.ForeignKey(Business, on_delete=models.PROTECT)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    action = models.CharField(max_length=40)
    target_id = models.PositiveBigIntegerField()
    occurred_at = models.DateTimeField(auto_now_add=True)
