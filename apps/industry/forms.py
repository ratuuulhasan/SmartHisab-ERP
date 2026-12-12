from uuid import uuid4
from django import forms
from django.http import Http404
from .policy import GRANTS, SECTORS


def choice(values, **kwargs):
    return forms.ChoiceField(choices=[(v,v) for v in values], **kwargs)


def number(label):
    return forms.IntegerField(label=label, min_value=1, max_value=2**63-1)


def action_form(op, raw=None):
    form = forms.Form(raw, initial={"key":uuid4()})
    form.fields["key"] = forms.UUIDField(widget=forms.HiddenInput)
    fields = {
        "setup":{"sector":choice(SECTORS), "modules":forms.MultipleChoiceField(choices=[(k,k) for k in GRANTS], required=False)},
        "rule":{"variant":number("Variant ID"), "mode":choice(["batch","serial","imei"]),
                "days":forms.IntegerField(label="Warranty days", min_value=0, max_value=3650, initial=0)},
        "case":{"identifier":forms.CharField(max_length=80), "sale":number("Original sale document ID"),
                "kind":choice(["warranty","repair"]), "note":forms.CharField(label="Reported problem", max_length=300)},
        "progress":{"case":number("Case ID"), "state":choice(["assessed","repairing","ready","declined","closed"]),
                    "note":forms.CharField(label="Service note", max_length=300)},
        "table":{"name":forms.CharField(label="Table name", max_length=60)}, "open":{"table":number("Table ID")},
        "item":{"ticket":number("Kitchen ticket ID"), "variant":number("Menu variant ID"),
                "qty":forms.IntegerField(min_value=1, max_value=999), "modifier":forms.CharField(required=False, max_length=160)},
        "bill":{"ticket":number("Kitchen ticket ID"), "shift":number("Open shift ID"),
                "expected":forms.DecimalField(label="Expected invoice total", min_value=0, max_digits=18, decimal_places=2),
                "cash":forms.DecimalField(label="Cash received", min_value=0, max_digits=18, decimal_places=2),
                "tracking":forms.CharField(label="Stock identifiers (if applicable)", max_length=16000, required=False)},
    }
    for action in ("send","serve","cancel"):
        fields[action] = {"ticket":number("Kitchen ticket ID")}
    if op not in fields:
        raise Http404
    form.fields.update(fields[op])
    return form
