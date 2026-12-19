from django.core.exceptions import ValidationError
from .models import FiscalYear, Period


def require_open(business, date):
    if (Period.objects.filter(business=business, start__lte=date, end__gte=date, locked=True).exists()
            or FiscalYear.objects.filter(business=business, start__lte=date, end__gte=date, closed=True).exists()):
        raise ValidationError("This accounting period is locked.")
