from django import forms
from .models import Grant
from apps.subscriptions.policy import policy


class NameForm(forms.Form):
    name = forms.CharField(max_length=120)


class RoleForm(NameForm):
    grants = forms.MultipleChoiceField(choices=Grant.choices, required=False, widget=forms.CheckboxSelectMultiple)


class WarehouseChoices(forms.ModelMultipleChoiceField):
    def label_from_instance(self, obj):
        return f"{obj.branch.name} / {obj.name}"


class MemberForm(forms.Form):
    email = forms.EmailField()
    role = forms.ModelChoiceField(queryset=None)
    branches = forms.ModelMultipleChoiceField(queryset=None, required=False)
    warehouses = WarehouseChoices(queryset=None, required=False,
        help_text="Select warehouses in the assigned branches. New warehouses require separate approval.")
    active = forms.BooleanField(required=False, initial=True)

    def __init__(self, *args, context, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["role"].queryset = context.business.role_set.order_by("name")
        self.fields["branches"].queryset = context.branches()
        terms = policy(context.business)
        if terms.permits("branch") and terms.permits("warehouse"):
            self.fields["warehouses"].queryset = context.locations(across=True).select_related("branch").order_by("branch__name", "name")
        else:
            self.fields.pop("warehouses")
        if not terms.permits("branch"):
            self.fields["branches"].queryset = self.fields["branches"].queryset.none()
            self.fields["branches"].widget = forms.MultipleHiddenInput()
