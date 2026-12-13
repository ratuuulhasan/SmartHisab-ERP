"""Shared starter settings for signup and the owner setup wizard."""
from django.core.exceptions import ValidationError

from apps.catalogue.models import Unit
from .policy import SECTORS, SERVICE, TRACE

TYPES = (*SECTORS, "shoe", "clothing", "wholesale", "hardware", "furniture", "super_shop")


def defaults(kind, features):
    if kind not in TYPES:
        raise ValidationError("Unknown business type.")
    sector = "grocery" if kind == "super_shop" else kind if kind in SECTORS else "general"
    modules = [module for module in SECTORS[sector] if module in features]
    if SERVICE in modules and TRACE not in modules:
        modules.remove(SERVICE)
    return {"sector": sector, "modules": modules}


def starter_units(business, kind):
    units = [("Each", "count")]
    if kind in ("grocery", "super_shop"):
        units += [("Kilogram", "mass"), ("Litre", "volume")]
    if kind == "clothing":
        units.append(("Metre", "length"))
    for name, dimension in units:
        if not Unit.objects.filter(business=business, name__iexact=name).exists():
            Unit.objects.create(business=business, name=name, dimension=dimension)
