"""Render model metadata only. Run via Django shell on the candidate revision."""
import csv
from io import StringIO

from django.apps import apps

from apps.subscriptions.portability import FIELDS, SCOPES


def inventory():
    output = StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["Model", "Table scope", "Direct columns", "Conditional output", "Other concrete fields"])
    models = {m._meta.label: m for m in apps.get_models() if m._meta.app_config.name.startswith("apps.")}
    if FIELDS.keys() - models.keys() or SCOPES.keys() - FIELDS.keys():
        raise ValueError("Unexpected model or scope in owner export")
    for label, model in sorted(models.items()):
        fields = FIELDS.get(label, "")
        scope = SCOPES.get(label, "business_id") if fields else "Excluded"
        conditional = "reason only if rejected, otherwise empty" if label == "subscriptions.Payment" else ""
        remaining = {f.attname for f in model._meta.concrete_fields} - set(fields.split())
        if conditional:
            remaining.remove("reason")
        writer.writerow([label, scope, fields, conditional, " ".join(sorted(remaining))])
    return output.getvalue()
