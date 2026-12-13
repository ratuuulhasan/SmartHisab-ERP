import re

from django import forms
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.utils.translation import get_language

from apps.authentication.models import User
from apps.industry.templates import TYPES
from apps.website.forms import plain
from .models import Offer, Referral, SalesLead
from .offers import can_start, public_offers

SECTOR_CHOICES = [(s, s.replace("_", " ").title()) for s in TYPES]


class OfferForm(forms.ModelForm):
    class Meta:
        model = Offer
        fields = ("visible", "branch", "warehouse", "prefix")
        labels = {"visible": "List on public pricing and allow eligible trials",
                  "branch": "First branch", "warehouse": "First warehouse", "prefix": "Invoice prefix"}


class OfferChoice(forms.ModelChoiceField):
    def label_from_instance(self, offer):
        unit = "দিন" if get_language() == "bn" else "days"
        return f"{offer.edition.package.name} · {offer.edition.trial_days} {unit}"

    def to_python(self, value):
        if value and (not re.fullmatch("[0-9]{1,19}", str(value)) or int(value) >= 2**63):
            raise ValidationError(self.error_messages["invalid_choice"], code="invalid_choice")
        return super().to_python(value)


class Tracking(forms.Form):
    referral = forms.SlugField(required=False, max_length=32, label="Referral code (optional)")
    campaign = forms.SlugField(required=False, max_length=50, widget=forms.HiddenInput)
    tracking_consent = forms.BooleanField(required=False,
        label="Allow referral, campaign and inquiry tracking through trial and paid signup (optional)")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if get_language() == "bn":
            self.fields["referral"].label = "রেফারেল কোড (ঐচ্ছিক)"
            self.fields["tracking_consent"].label = "ট্রায়াল ও পেইড নিবন্ধনে রেফারেল, প্রচার ও অনুসন্ধান ট্র্যাক করার অনুমতি দিচ্ছি (ঐচ্ছিক)"

    def clean(self):
        values = super().clean()
        code = values.get("referral", "").upper()
        values["referral"] = None
        if not values.get("tracking_consent"):
            values["campaign"] = ""
        elif code:
            values["referral"] = Referral.objects.filter(code=code, active=True).first()
            if not values["referral"]:
                self.add_error("referral", "Invalid or inactive referral code.")
        return values


class Inquiry(Tracking):
    kind = forms.ChoiceField(choices=SalesLead.TYPES)
    name = forms.CharField(max_length=100, validators=[plain])
    business_name = forms.CharField(max_length=120, validators=[plain])
    email = forms.EmailField(max_length=254)
    message = forms.CharField(widget=forms.Textarea, max_length=1000, validators=[plain])
    consent = forms.BooleanField(label="I agree to be contacted about this request.")
    field_order = ["kind", "name", "business_name", "email", "message", "consent"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if get_language() == "bn":
            self.fields["kind"].choices = [("contact", "যোগাযোগ"), ("demo", "ডেমো চাই"), ("quote", "দরপত্র চাই")]
            for key, title in {"kind": "অনুরোধ", "name": "নাম", "business_name": "ব্যবসার নাম",
                    "email": "ইমেইল", "message": "বার্তা", "consent": "এই অনুরোধ নিয়ে যোগাযোগে সম্মতি দিচ্ছি"}.items():
                self.fields[key].label = title


class CodeForm(forms.ModelForm):
    label = forms.CharField(max_length=100, validators=[plain])

    class Meta:
        model = Referral
        fields = ("code", "label")

    def clean_code(self):
        return self.cleaned_data["code"].upper()


class FollowForm(forms.Form):
    status = forms.ChoiceField(choices=SalesLead.STATES)
    note = forms.CharField(widget=forms.Textarea, max_length=1000, validators=[plain])
    version = forms.IntegerField(min_value=0, widget=forms.HiddenInput)


class Registration(Tracking):
    owner = forms.CharField(max_length=150, validators=[plain], label="Owner name")
    shop = forms.CharField(max_length=120, validators=[plain], label="Business name")
    sector = forms.ChoiceField(choices=SECTOR_CHOICES, label="Business type")
    email = forms.EmailField(max_length=254)
    phone = forms.CharField(max_length=30, help_text="Bangladesh mobile or international number with +country code")
    offer = OfferChoice(queryset=Offer.objects.none(), label="Trial package")
    terms_id = forms.IntegerField(widget=forms.HiddenInput, min_value=1, max_value=2**63-1)
    accepted = forms.BooleanField(label="I accept the terms and conditions")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        rows = public_offers()
        self.fields["offer"].queryset = rows.filter(pk__in=[o.pk for o in rows if can_start(o.edition)])
        if get_language() == "bn":
            for key, label in {"owner": "মালিকের নাম", "shop": "ব্যবসার নাম", "sector": "ব্যবসার ধরন",
                               "email": "ইমেইল", "phone": "মোবাইল নম্বর", "offer": "ট্রায়াল প্যাকেজ",
                               "accepted": "আমি শর্তাবলিতে সম্মত"}.items():
                self.fields[key].label = label
            self.fields["phone"].help_text = "বাংলাদেশি মোবাইল নম্বর অথবা + সহ আন্তর্জাতিক নম্বর"

    def clean_email(self):
        return self.cleaned_data["email"].lower()

    def clean_phone(self):
        phone = re.sub(r"[ ()-]", "", self.cleaned_data["phone"])
        if re.fullmatch("01[3-9][0-9]{8}", phone):
            phone = "+88" + phone
        if not re.fullmatch(r"\+[1-9][0-9]{7,14}", phone):
            raise ValidationError("Enter a valid international phone number.")
        return phone


class Confirmation(forms.Form):
    email_code = forms.RegexField(r"^[0-9]{8}$", max_length=8, label="Email verification code",
                                  widget=forms.PasswordInput(attrs={"inputmode": "numeric", "autocomplete": "one-time-code"}))
    phone_code = forms.RegexField(r"^[0-9]{8}$", max_length=8, label="SMS verification code",
                                  widget=forms.PasswordInput(attrs={"inputmode": "numeric", "autocomplete": "one-time-code"}))
    password = forms.CharField(max_length=128, strip=False, widget=forms.PasswordInput)
    confirm = forms.CharField(max_length=128, strip=False, widget=forms.PasswordInput, label="Confirm password")

    def __init__(self, *args, phone_required=False, **kwargs):
        super().__init__(*args, **kwargs)
        if get_language() == "bn":
            for key, label in {"email_code": "ইমেইল কোড", "phone_code": "এসএমএস কোড",
                               "password": "পাসওয়ার্ড", "confirm": "পাসওয়ার্ড আবার লিখুন"}.items():
                self.fields[key].label = label
        for key in ("password", "confirm"):
            self.fields[key].widget.attrs["autocomplete"] = "new-password"
        if not phone_required:
            self.fields.pop("phone_code")

    def clean(self):
        data = super().clean()
        if data.get("password") != data.get("confirm"):
            self.add_error("confirm", "Passwords must match.")
        if data.get("password"):
            validate_password(data["password"], User())
        return data
