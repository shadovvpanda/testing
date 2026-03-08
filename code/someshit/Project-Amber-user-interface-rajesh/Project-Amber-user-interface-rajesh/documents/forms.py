from django import forms
from .models import Document

ALLOWED_EXTENSIONS = [".pdf", ".doc", ".docx"]


class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ["title", "description", "file", "category", "access_level"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["file"].required = False

    def clean_file(self):
        f = self.cleaned_data.get("file")
        if f:
            ext = "." + f.name.rsplit(".", 1)[-1].lower() if "." in f.name else ""
            if ext not in ALLOWED_EXTENSIONS:
                raise forms.ValidationError(
                    f"Allowed file types: {', '.join(ALLOWED_EXTENSIONS)}"
                )
            return f
        if self.instance and self.instance.pk and self.instance.file:
            return self.instance.file
        return f


class DocumentAccessForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ["access_level", "allowed_users", "allowed_groups"]
        widgets = {
            "allowed_users": forms.SelectMultiple(attrs={"size": 10}),
            "allowed_groups": forms.SelectMultiple(attrs={"size": 5}),
        }
