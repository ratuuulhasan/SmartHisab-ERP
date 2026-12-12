from decimal import Decimal
from uuid import uuid4
from django import forms
from django.utils import timezone

from apps.catalogue.models import Variant
from apps.tenants.models import Membership
from apps.trading.models import Contact
from .models import CustomerGroup, FollowUp, Lead, MessageTemplate, Profile


class GroupForm(forms.Form):
    name = forms.CharField(max_length=100)


class ProfileForm(forms.Form):
    revision = forms.IntegerField(required=False,min_value=1,widget=forms.HiddenInput)
    contact = forms.ModelChoiceField(queryset=Contact.objects.none())
    group = forms.ModelChoiceField(queryset=CustomerGroup.objects.none(),required=False)
    enrolled = forms.BooleanField(required=False,label="Customer agreed to loyalty membership")
    email = forms.EmailField(required=False)
    phone = forms.RegexField(r"^\+[1-9]\d{6,14}$",required=False,label="International phone number")
    email_consent = forms.BooleanField(required=False,label="Customer opted into email")
    sms_consent = forms.BooleanField(required=False,label="Customer opted into SMS")
    evidence = forms.CharField(max_length=200,label="Consent or withdrawal record/reference")

    def clean(self):
        data = super().clean()
        for flag,field in [("email_consent","email"),("sms_consent","phone")]:
            if data.get(flag) and not data.get(field):
                self.add_error(field,"Provide the verified destination.")
        return data


class LeadForm(forms.Form):
    existing = forms.ModelChoiceField(queryset=Lead.objects.none(),required=False,label="Existing lead to update")
    name = forms.CharField(max_length=120)
    stage = forms.ChoiceField(choices=[(s,s.title()) for s in ("new","qualified","won","lost")])
    contact = forms.ModelChoiceField(queryset=Contact.objects.none(),required=False)


class FollowForm(forms.Form):
    lead = forms.ModelChoiceField(queryset=Lead.objects.none())
    due = forms.DateField(initial=timezone.localdate,widget=forms.DateInput(attrs={"type":"date"}))
    note = forms.CharField(max_length=500)


class DoneForm(forms.Form):
    followup = forms.ModelChoiceField(queryset=FollowUp.objects.none())


class RewardForm(forms.Form):
    points_per_hundred = forms.DecimalField(min_value=0,max_digits=7,decimal_places=2,label="Points per 100 BDT of net sales")
    point_value = forms.DecimalField(min_value=Decimal(".01"),max_digits=12,decimal_places=2,label="Store credit per point (BDT)")


class PromoForm(forms.Form):
    code = forms.RegexField(r"^[a-zA-Z0-9-]+$",max_length=40)
    group = forms.ModelChoiceField(queryset=CustomerGroup.objects.none(),required=False)
    starts = forms.DateField(widget=forms.DateInput(attrs={"type":"date"}))
    ends = forms.DateField(widget=forms.DateInput(attrs={"type":"date"}))
    percent = forms.DecimalField(min_value=Decimal(".01"),max_value=100,decimal_places=2)
    active = forms.BooleanField(required=False)
    def clean(self):
        data = super().clean()
        if data.get("ends") and data.get("starts") and data["ends"]<data["starts"]:
            self.add_error("ends","End date precedes start.")
        return data


class CommissionForm(forms.Form):
    member = forms.ModelChoiceField(queryset=Membership.objects.none())
    percent = forms.DecimalField(min_value=0,max_value=100,decimal_places=2,label="Percent of net sales; zero disables")


class Keyed(forms.Form):
    key = forms.UUIDField(initial=uuid4,widget=forms.HiddenInput)


class IssueForm(Keyed):
    amount = forms.DecimalField(min_value=Decimal(".01"),max_digits=14,decimal_places=2)
    tender = forms.ChoiceField(choices=[("Cash","Back-office cash"),("Bank","Verified bank payment")])


class ClaimForm(Keyed):
    profile = forms.ModelChoiceField(queryset=Profile.objects.none())
    code = forms.RegexField(r"^[A-Fa-f0-9]{32}$",widget=forms.PasswordInput)
    amount = forms.DecimalField(min_value=Decimal(".01"),max_digits=14,decimal_places=2)


class RedeemForm(Keyed):
    profile = forms.ModelChoiceField(queryset=Profile.objects.none())
    points = forms.IntegerField(min_value=1,max_value=10**12)


class TemplateForm(forms.Form):
    name = forms.CharField(max_length=100)
    channel = forms.ChoiceField(choices=[("email","Email"),("sms","SMS")])
    body = forms.CharField(max_length=600,widget=forms.Textarea,help_text="Optional placeholders: {customer} and {business}.")


class ScheduleForm(Keyed):
    profile = forms.ModelChoiceField(queryset=Profile.objects.none())
    template = forms.ModelChoiceField(queryset=MessageTemplate.objects.none())
    due = forms.DateTimeField(initial=timezone.localtime,widget=forms.DateTimeInput(format="%Y-%m-%dT%H:%M",attrs={"type":"datetime-local"}))


class PublishForm(forms.Form):
    title = forms.CharField(max_length=120,label="Public shop title")
    active = forms.BooleanField(required=False,label="Publish catalogue")
    prices = forms.BooleanField(required=False,label="Show retail prices")


class ListingForm(forms.Form):
    variant = forms.ModelChoiceField(queryset=Variant.objects.none())
    title = forms.CharField(max_length=120,label="Public item title")
    category = forms.CharField(max_length=80,required=False,label="Public category")
    visible = forms.BooleanField(required=False,label="Publish this item")


ACTIONS = {
    "group":("crm","crm.manage","Customer group",GroupForm),
    "profile":("crm","crm.manage","Customer profile and consent",ProfileForm),
    "lead":("crm","crm.manage","Create or update lead",LeadForm),
    "follow":("crm","crm.manage","Plan follow-up",FollowForm),
    "done":("crm","crm.manage","Complete follow-up",DoneForm),
    "reward":("rewards","rewards.manage","Loyalty rule",RewardForm),
    "promotion":("rewards","rewards.manage","Promotion",PromoForm),
    "issue":("rewards","rewards.post","Issue paid gift card",IssueForm),
    "claim":("rewards","rewards.post","Convert gift card to store credit",ClaimForm),
    "redeem":("rewards","rewards.post","Convert points to store credit",RedeemForm),
    "commission":("commissions","commissions.manage","Employee commission rule",CommissionForm),
    "template":("messaging","messaging.send","Create notification template",TemplateForm),
    "schedule":("messaging","messaging.send","Schedule notification or reminder",ScheduleForm),
    "publish":("public_catalogue","public_catalogue.publish","Public catalogue settings",PublishForm),
    "listing":("public_catalogue","public_catalogue.publish","Public catalogue item",ListingForm),
}


def form_for(ctx,action,data=None):
    form = ACTIONS[action][3](data)
    for field in form.fields.values():
        if not isinstance(field,forms.ModelChoiceField):
            continue
        model = field.queryset.model
        rows = model.objects.filter(business=ctx.business)
        if model==Membership:
            from django.db.models import Q
            rows = rows.filter(Q(user_id=ctx.business.owner_id)|Q(branchaccess__branch=ctx.branch),
                               active=True,user__is_active=True).distinct().select_related("user")
            field.label_from_instance = lambda member: member.user.email
        elif model==Contact:
            rows = rows.filter(customer=True)
        elif model!=Variant:
            rows = rows.filter(branch=ctx.branch)
        if model==Profile:
            rows = rows.select_related("contact")
        field.queryset = rows.order_by("pk")
    return form
