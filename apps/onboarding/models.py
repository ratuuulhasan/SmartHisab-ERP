from django.db import models

from apps.tenants.models import Branch, Business, Warehouse


class Progress(models.Model):
    business = models.OneToOneField(Business, primary_key=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(Branch, null=True, on_delete=models.PROTECT)
    warehouse = models.ForeignKey(Warehouse, null=True, on_delete=models.PROTECT)
    template = models.SlugField(max_length=20, blank=True)
    completed = models.JSONField(default=list)
    skipped = models.JSONField(default=list)
    version = models.PositiveIntegerField(default=0)
    updated = models.DateTimeField(auto_now=True)
    rate = models.DecimalField(max_digits=6, decimal_places=3, default=0)
    inclusive = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(rate__gte=0, rate__lte=100),
                                   name="onboarding_valid_tax_rate"),
            models.CheckConstraint(condition=models.Q(warehouse=None) | models.Q(branch__isnull=False),
                                   name="onboarding_warehouse_branch"),
        ]

    @property
    def step(self):
        handled = set(self.completed + self.skipped)
        return next((n for n in range(1, 13) if n not in handled), 13)
