import re
from decimal import Decimal, InvalidOperation
from django import forms
from django.core.exceptions import ValidationError

from .models import Attribute, Brand, Category, Kind, Option, PriceGroup, Unit, Variant

IDENTIFIER = re.compile(r"[A-Z0-9][A-Z0-9._/-]{0,47}\Z", re.ASCII)


def identifier(value):
    if not value.isascii() or not IDENTIFIER.fullmatch(value.upper()):
        raise ValidationError("Use 1–48 ASCII letters, digits, dots, slashes, underscores or hyphens.")
    return value.upper()


def money(required=True):
    return forms.DecimalField(required=required, min_value=0, max_digits=14, decimal_places=2)


class ScopedForm(forms.Form):
    relations = {}

    def __init__(self, *args, ctx, **kwargs):
        super().__init__(*args, **kwargs)
        self.ctx = ctx
        for field, model in self.relations.items():
            self.fields[field].queryset = model.objects.filter(business=ctx.business).order_by("name", "pk")


class NameForm(forms.Form):
    name = forms.CharField(max_length=120)


class UnitForm(ScopedForm):
    name = forms.CharField(max_length=120)
    dimension = forms.ChoiceField(choices=Unit._meta.get_field("dimension").choices)
    root = forms.ModelChoiceField(queryset=Unit.objects.none(), required=False, label="Base unit")
    factor = forms.DecimalField(max_digits=18, decimal_places=6, min_value=Decimal(".000001"), initial=1,
                                help_text="Number of base units per unit. Use 1 for a base unit.")
    relations = {"root": Unit}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["root"].queryset = self.fields["root"].queryset.filter(root__isnull=True)


class OptionForm(ScopedForm):
    attribute = forms.ModelChoiceField(queryset=Attribute.objects.none())
    name = forms.CharField(max_length=80)
    relations = {"attribute": Attribute}


class ProductFields(ScopedForm):
    name = forms.CharField(max_length=160)
    category = forms.ModelChoiceField(queryset=Category.objects.none(), required=False)
    brand = forms.ModelChoiceField(queryset=Brand.objects.none(), required=False)
    relations = {"category": Category, "brand": Brand}


class EditProductForm(ProductFields):
    active = forms.BooleanField(required=False)


class VariantForm(ScopedForm):
    sku = forms.CharField(max_length=48)
    barcode = forms.CharField(max_length=48, required=False, help_text="Leave blank to use the SKU.")
    options = forms.ModelMultipleChoiceField(queryset=Option.objects.none(), required=False,
                                            help_text="Choose one value per attribute for a variable product.")
    retail = money()
    minimum = money(required=False)
    cost = money(required=False)
    relations = {"options": Option}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["options"].queryset = self.fields["options"].queryset.select_related("attribute")
        if not self.ctx.allows("product.cost"):
            self.fields.pop("cost")

    def clean_sku(self):
        return identifier(self.cleaned_data["sku"])

    def clean_barcode(self):
        value = self.cleaned_data["barcode"]
        return identifier(value) if value else self.cleaned_data.get("sku", "")

    def clean(self):
        data = super().clean()
        data["minimum"] = data.get("minimum") or Decimal(0)
        if data.get("retail") is not None and data["retail"] < data["minimum"]:
            self.add_error("retail", "Retail price must meet the minimum selling price.")
        if "cost" in self.data and "cost" not in self.fields:
            self.add_error(None, "Purchase cost permission is required.")
        return data


class ComponentsForm(ScopedForm):
    components = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 3}), max_length=5000,
        help_text="For combos, enter one component per line as SKU,quantity in its product unit.")

    def clean_components(self):
        components = []
        seen = set()
        for line in self.cleaned_data["components"].splitlines():
            try:
                code, number = line.split(",")
                sku = identifier(code.strip())
                quantity = forms.DecimalField(max_digits=18, decimal_places=6, min_value=Decimal(".000001")).clean(number.strip())
                if quantity is None:
                    raise ValueError
            except (ValueError, InvalidOperation, ValidationError) as exc:
                raise ValidationError("Enter a valid component SKU and positive quantity on each line.") from exc
            if sku in seen:
                raise ValidationError("Each component SKU may occur once.")
            seen.add(sku)
            components.append((sku, quantity))
        if len(components) > 50:
            raise ValidationError("Use at most 50 components.")
        return components


class NewProductForm(VariantForm, ProductFields, ComponentsForm):
    kind = forms.ChoiceField(choices=Kind.choices)
    unit = forms.ModelChoiceField(queryset=Unit.objects.none())
    relations = {**VariantForm.relations, **ProductFields.relations, "unit": Unit}


class RemovalForm(forms.Form):
    confirm = forms.BooleanField(label="Remove this product image")


class ConversionForm(ScopedForm):
    source = forms.ModelChoiceField(queryset=Unit.objects.none())
    target = forms.ModelChoiceField(queryset=Unit.objects.none())
    quantity = forms.DecimalField(min_value=0, decimal_places=6, max_digits=18)
    relations = {"source": Unit, "target": Unit}


class PriceForm(ScopedForm):
    group = forms.ModelChoiceField(queryset=PriceGroup.objects.none(), required=False)
    scope = forms.ChoiceField(choices=[("global", "All branches"), ("branch", "Active branch")])
    min_quantity = forms.DecimalField(max_digits=18, decimal_places=6, min_value=Decimal(".000001"), initial=1)
    amount = money()
    starts = forms.DateField(widget=forms.DateInput(attrs={"type":"date"}))
    ends = forms.DateField(required=False, widget=forms.DateInput(attrs={"type":"date"}), label="End date (exclusive)")
    relations = {"group": PriceGroup}


class ImageForm(forms.Form):
    image = forms.FileField()
    alt = forms.CharField(max_length=160, label="Image description")
