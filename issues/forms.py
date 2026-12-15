from django import forms

from .models import Issue


class Issueform(forms.ModelForm):
    class Meta:
        model = Issue
        fields = ["title", "description", "steps"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Coupon does not reduce the total"}),
            "description": forms.Textarea(attrs={"rows": 3, "placeholder": "What went wrong?"}),
            "steps": forms.Textarea(attrs={"rows": 2, "placeholder": "What should have happened?"}),
        }
