from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models.functions import Upper

from apps.tenants.models import Branch, NamedRecord, Owned


class Category(NamedRecord):
    pass


class ProductImport(Owned):
    actor = models.ForeignKey("authentication.User", on_delete=models.PROTECT)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, null=True)
    created = models.DateTimeField(auto_now_add=True)
    applied = models.DateTimeField(null=True)
    state = models.CharField(max_length=10)
    count = models.PositiveIntegerField()
    rows = models.JSONField(default=list)
    errors = models.JSONField(default=list)


class Brand(NamedRecord):
    pass


class PriceGroup(NamedRecord):
    """Business-defined retail, wholesale, dealer or other customer price group."""


class Unit(NamedRecord):
    dimension = models.CharField(max_length=12, choices=[(x, x.title()) for x in ("count", "mass", "volume", "length", "time", "area")])
    root = models.ForeignKey("self", null=True, blank=True, on_delete=models.PROTECT)
    factor = models.DecimalField(max_digits=18, decimal_places=6, default=1, validators=[MinValueValidator(Decimal(".000001"))])

    class Meta(NamedRecord.Meta):
        constraints = [*NamedRecord.Meta.constraints,
            models.CheckConstraint(condition=models.Q(factor__gt=0) & (models.Q(root__isnull=False) | models.Q(factor=1)), name="unit_positive_base_factor")]

    def clean(self):
        if self.root_id and (self.root.business_id != self.business_id or self.root.root_id
                             or self.root.dimension != self.dimension or self.root_id == self.pk):
            raise ValidationError({"root": "Select a base unit of the same business and dimension."})

    def convert(self, quantity, target):
        if self.business_id != target.business_id or (self.root_id or self.pk) != (target.root_id or target.pk):
            raise ValidationError("The units belong to different conversion families.")
        return quantity * self.factor / target.factor


class Attribute(NamedRecord):
    pass


class Option(Owned):
    attribute = models.ForeignKey(Attribute, on_delete=models.PROTECT)
    name = models.CharField(max_length=80)

    class Meta(Owned.Meta):
        constraints = [*Owned.Meta.constraints, models.UniqueConstraint(fields=["attribute", "name"], name="unique_attribute_option")]

    def __str__(self):
        return f"{self.attribute.name} · {self.name}"


class Kind(models.TextChoices):
    SIMPLE = "simple", "Simple"
    VARIABLE = "variable", "Variable"
    SERVICE = "service", "Service"
    COMBO = "combo", "Combo"


class Product(Owned):
    name = models.CharField(max_length=160)
    kind = models.CharField(max_length=12, choices=Kind.choices)
    category = models.ForeignKey(Category, null=True, blank=True, on_delete=models.PROTECT)
    brand = models.ForeignKey(Brand, null=True, blank=True, on_delete=models.PROTECT)
    unit = models.ForeignKey(Unit, on_delete=models.PROTECT)
    active = models.BooleanField(default=True)

    class Meta(Owned.Meta):
        indexes = [models.Index(fields=["business", "name"])]


class Variant(Owned):
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="variants")
    sku = models.CharField(max_length=48)
    barcode = models.CharField(max_length=48)
    combination = models.CharField(max_length=240, blank=True)
    retail = models.DecimalField(max_digits=14, decimal_places=2)
    cost = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    minimum = models.DecimalField(max_digits=14, decimal_places=2, default=0)

    class Meta(Owned.Meta):
        constraints = [*Owned.Meta.constraints,
            models.UniqueConstraint(Upper("sku"), "business", name="catalogue_sku_ci"),
            models.UniqueConstraint(Upper("barcode"), "business", name="catalogue_barcode_ci"),
            models.UniqueConstraint(fields=["product","combination"], name="variant_combination"),
            models.CheckConstraint(condition=models.Q(minimum__gte=0, retail__gte=models.F("minimum")) &
                                   (models.Q(cost__isnull=True) | models.Q(cost__gte=0)), name="valid_variant_prices"),
            models.CheckConstraint(condition=~models.Q(sku="") & ~models.Q(barcode=""), name="variant_identifiers_present")]

    def __str__(self):
        return self.sku


class Selection(Owned):
    variant = models.ForeignKey(Variant, on_delete=models.CASCADE, related_name="selections")
    option = models.ForeignKey(Option, on_delete=models.PROTECT)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["variant","option"], name="unique_variant_option")]


class Component(Owned):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="components")
    variant = models.ForeignKey(Variant, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=18, decimal_places=6)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["product","variant"], name="unique_combo_component"),
                       models.CheckConstraint(condition=models.Q(quantity__gt=0), name="positive_part_quantity")]


class ProductImage(Owned):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    jpeg = models.BinaryField()
    alt = models.CharField(max_length=160)


class PriceRule(Owned):
    variant = models.ForeignKey(Variant, on_delete=models.PROTECT, related_name="rules")
    group = models.ForeignKey(PriceGroup, blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(Branch, blank=True, null=True, on_delete=models.PROTECT)
    min_quantity = models.DecimalField(max_digits=18, decimal_places=6, default=1)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    starts = models.DateField()
    ends = models.DateField(blank=True, null=True)

    class Meta:
        indexes = [models.Index(fields=["business","variant","starts"])]
        constraints = [models.CheckConstraint(condition=models.Q(min_quantity__gt=0, amount__gte=0) &
                           (models.Q(ends__isnull=True) | models.Q(ends__gt=models.F("starts"))), name="valid_catalogue_price_rule")]
