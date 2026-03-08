from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.models import User, Group
from django.utils.html import format_html
from unfold.admin import ModelAdmin
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

from .models import GalleryImage

admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass


@admin.register(GalleryImage)
class GalleryImageAdmin(ModelAdmin):
    list_display = ["image_thumbnail", "title", "order", "is_visible", "uploaded_by", "uploaded_at"]
    list_editable = ["order", "is_visible"]
    list_filter = ["is_visible", "uploaded_at"]
    search_fields = ["title", "caption"]
    readonly_fields = ["image_preview", "uploaded_by"]

    def get_changeform_initial_data(self, request):
        return {"uploaded_by": request.user.pk}

    def save_model(self, request, obj, form, change):
        if not change:
            obj.uploaded_by = request.user
        super().save_model(request, obj, form, change)

    @admin.display(description="Image")
    def image_thumbnail(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" alt="" style="max-height: 48px; width: auto;" />',
                obj.image.url,
            )
        return "—"

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" alt="" style="max-width: 300px; height: auto;" />',
                obj.image.url,
            )
        return "—"
    image_preview.short_description = "Preview"
