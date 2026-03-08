from django.contrib import admin
from unfold.admin import ModelAdmin
from unfold.contrib.forms.widgets import WysiwygWidget
from .models import Notice


@admin.register(Notice)
class NoticeAdmin(ModelAdmin):
    list_display = ["title", "author", "pinned", "status", "has_document", "created_at"]
    list_filter = ["status", "pinned", "created_at"]
    search_fields = ["title", "body"]
    readonly_fields = ["author"]
    actions = ["publish_selected"]

    def get_changeform_initial_data(self, request):
        return {"author": request.user.pk}

    def save_model(self, request, obj, form, change):
        if not change:
            obj.author = request.user
        super().save_model(request, obj, form, change)

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == "body":
            kwargs["widget"] = WysiwygWidget()
        return super().formfield_for_dbfield(db_field, request, **kwargs)

    @admin.display(boolean=True, description="Document")
    def has_document(self, obj):
        return bool(obj.document)

    @admin.action(description="Publish selected notices")
    def publish_selected(self, request, queryset):
        updated = queryset.update(status=Notice.PUBLISHED)
        self.message_user(request, f"{updated} notice(s) published.")
