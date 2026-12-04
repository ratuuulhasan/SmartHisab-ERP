from django import forms
from .models import Grant


class NameForm(forms.Form):
    name = forms.CharField(max_length=120)


class RoleForm(NameForm):
    grants = forms.MultipleChoiceField(choices=Grant.choices, required=False, widget=forms.CheckboxSelectMultiple)


class MemberForm(forms.Form):
    email = forms.EmailField()
    role = forms.ModelChoiceField(queryset=None)
    branches = forms.ModelMultipleChoiceField(queryset=None, required=False)
    active = forms.BooleanField(required=False, initial=True)

    def __init__(self, *args, context, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["role"].queryset = context.business.role_set.order_by("name")
        self.fields["branches"].queryset = context.branches()
