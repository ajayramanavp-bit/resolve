from django import forms
from .models import Issue
class Issueform(forms.ModelForm):
    class Meta:
        model=Issue
        fields=['title','description','steps']