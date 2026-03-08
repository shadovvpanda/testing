from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Document


@admin.register(Document)
class DocumentAdmin(ModelAdmin):
    list_display = ["title", "category", "access_level", "uploaded_by", "uploaded_at"]
    list_filter = ["access_level", "category"]
    readonly_fields = ["uploaded_by"]
    filter_horizontal = ["allowed_users", "allowed_groups"]

    def get_changeform_initial_data(self, request):
        return {"uploaded_by": request.user.pk}

    def save_model(self, request, obj, form, change):
        if not change:
            obj.uploaded_by = request.user
        super().save_model(request, obj, form, change)
