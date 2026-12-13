from decimal import Decimal

from django import forms
from django.db.models.functions import Now
from django.core.validators import RegexValidator
from .models import Announcement, Coupon, Edition, Feature, PlatformSettings, Price, RESOURCES, Ticket


class PublishForm(forms.Form):
    setup_fee = forms.DecimalField(required=False, min_value=0, max_digits=14, decimal_places=2,
                                   label="One-time fee on first paid subscription (all cycles)")
    name = forms.CharField(max_length=100, label="Package name (reuse to publish a revision)")
    features = forms.MultipleChoiceField(choices=Feature.choices, widget=forms.CheckboxSelectMultiple)
    currency = forms.CharField(max_length=3, initial="BDT", validators=[RegexValidator("^[A-Z]{3}$")])
    trial_days = forms.IntegerField(min_value=0, max_value=365, initial=0)
    grace_days = forms.IntegerField(min_value=0, max_value=365, initial=0)
    expired_read = forms.BooleanField(required=False, initial=True, label="Allow workspace reads after expiry")
    expired_export = forms.BooleanField(required=False, label="Allow owner data export after expiry")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for key in RESOURCES:
            self.fields[key] = forms.IntegerField(required=False, min_value=1 if key == "users" else 0,
                max_value=2**63-1, help_text="Leave blank for unlimited.")
        self.fields["usage_units"].label = "POS sales per subscription term"
        self.fields["usage_units"].help_text = "Each posted sale counts once. Leave blank for unlimited."
        for months, label in [(1, "Monthly"), (3, "Quarterly"), (12, "Yearly")]:
            self.fields[f"price_{months}"] = forms.DecimalField(label=label + " price", required=False,
                max_digits=14, decimal_places=2, min_value=Decimal("0.01"))

    def clean(self):
        data = super().clean()
        data["limits"] = {key: data[key] for key in RESOURCES if data.get(key) is not None}
        data["prices"] = {m: data[f"price_{m}"] for m in (1, 3, 12) if data.get(f"price_{m}") is not None}
        if not data["prices"]:
            raise forms.ValidationError("Enter at least one billing cycle price.")
        if "warehouse" in data.get("features", []) and "branch" not in data["features"]:
            raise forms.ValidationError("Warehouses require branch access.")
        return data


class SettingsForm(forms.ModelForm):
    class Meta:
        model = PlatformSettings
        fields = ["name", "color", "maintenance", "trial", "bank_instructions", "mobile_instructions"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["trial"].queryset = Edition.objects.filter(sellable=True, trial_days__gt=0)


class CouponForm(forms.ModelForm):
    class Meta:
        model = Coupon
        fields = ["code", "percent", "ends"]

    def clean_code(self):
        return self.cleaned_data["code"].upper()


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ["title", "body"]


class RenewalForm(forms.Form):
    price = forms.ModelChoiceField(queryset=Price.objects.filter(edition__sellable=True,
                                   edition__published__lte=Now()).select_related("edition__package"))
    coupon = forms.CharField(max_length=50, required=False)
    key = forms.UUIDField(widget=forms.HiddenInput)


class ReceiptForm(forms.Form):
    method = forms.ChoiceField()
    evidence = forms.FileField(required=False, help_text="Optional PNG or JPEG, up to 1 MiB. Hide sensitive details.")

    def __init__(self, methods, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["method"].choices = [(key, label) for key, (label, _) in methods.items()]

    reference = forms.CharField(max_length=100)
    amount = forms.DecimalField(max_digits=14, decimal_places=2)
    currency = forms.CharField(max_length=3)


class ConfirmWithdrawal(forms.Form):
    confirm = forms.BooleanField(label="Withdraw this unpaid invoice")


class ScheduleForm(forms.Form):
    price = forms.ModelChoiceField(queryset=Price.objects.filter(edition__sellable=True, edition__published__lte=Now()),
                                   required=False, empty_label="Disable scheduled invoices")
    lead_days = forms.IntegerField(min_value=0, max_value=28, label="Days before coverage ends")


class PreferencesForm(forms.Form):
    name = forms.CharField(max_length=120, required=False, label="Invoice name (defaults to business name)")
    address = forms.CharField(max_length=300, required=False, label="Billing address")
    reminder_days = forms.TypedMultipleChoiceField(coerce=int, required=False, widget=forms.CheckboxSelectMultiple,
        choices=[(n, f"{n} days before" if n > 1 else "One day before" if n else "On expiry")
                 for n in (30, 14, 7, 3, 1, 0)], label="Portal reminders")
    email_reminders = forms.BooleanField(required=False, label="Also email these reminders to my owner account")


class CancellationForm(forms.Form):
    reason = forms.CharField(max_length=500, widget=forms.Textarea)
    confirm = forms.BooleanField(label="Request cancellation review and stop scheduled invoices. Existing terms and invoices remain until review.")


class VerificationForm(forms.Form):
    decision = forms.ChoiceField(choices=[("", "Choose after checking the statement"),
                                         ("approve", "Verify payment"), ("reject", "Reject payment")])
    reason = forms.CharField(max_length=250, label="Verification evidence or rejection reason")


class TrialForm(forms.Form):
    edition = forms.ModelChoiceField(queryset=Edition.objects.filter(sellable=True, trial_days__gt=0))


class OnboardForm(forms.Form):
    name = forms.CharField(max_length=120)
    owner_email = forms.EmailField()


class ReplyForm(forms.Form):
    body = forms.CharField(max_length=4000, widget=forms.Textarea)
    attachment = forms.FileField(required=False, help_text="Private PNG or JPEG up to 1 MiB. Remove passwords and payment details.")


class TicketForm(ReplyForm):
    subject = forms.CharField(max_length=120)
    category = forms.ChoiceField(choices=Ticket.CATEGORIES, required=False)
    priority = forms.ChoiceField(choices=Ticket.PRIORITIES, required=False)
    field_order = ["subject", "category", "priority", "body", "attachment"]


class RefundForm(forms.Form):
    payment = forms.IntegerField(min_value=1, max_value=2**63-1, label="Verified payment ID")
    reference = forms.SlugField(max_length=100, label="External refund reference")
    amount = forms.DecimalField(max_digits=14, decimal_places=2, min_value=Decimal("0.01"))
    confirmed = forms.BooleanField(label="I verified this refund against the external statement in the payment currency.")


class GrantForm(forms.Form):
    staff_email = forms.EmailField()
    purpose = forms.CharField(max_length=200)
    hours = forms.IntegerField(min_value=1, max_value=24)
