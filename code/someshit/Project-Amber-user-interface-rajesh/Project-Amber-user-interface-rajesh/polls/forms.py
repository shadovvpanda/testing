from django import forms
from .models import Poll, PollOption


class PollForm(forms.ModelForm):
    class Meta:
        model = Poll
        fields = ["title", "description", "start_at", "end_at"]
        widgets = {
            "start_at": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "end_at": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in ["start_at", "end_at"]:
            self.fields[f].input_formats = ["%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M", "%Y-%m-%d"]

    def clean(self):
        data = super().clean()
        start_at = data.get("start_at")
        end_at = data.get("end_at")
        if start_at and end_at and start_at >= end_at:
            raise forms.ValidationError("End date/time must be after start date/time.")
        return data


class PollOptionForm(forms.ModelForm):
    class Meta:
        model = PollOption
        fields = ["text"]


PollOptionFormSet = forms.inlineformset_factory(
    Poll,
    PollOption,
    form=PollOptionForm,
    extra=2,
    min_num=2,
    validate_min=True,
)
