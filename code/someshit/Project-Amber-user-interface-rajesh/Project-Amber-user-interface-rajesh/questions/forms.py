from django import forms
from .models import MemberQuestion


class MemberQuestionForm(forms.ModelForm):
    class Meta:
        model = MemberQuestion
        fields = ["question"]
        widgets = {
            "question": forms.Textarea(attrs={"rows": 4, "placeholder": "Type your question here..."}),
        }
