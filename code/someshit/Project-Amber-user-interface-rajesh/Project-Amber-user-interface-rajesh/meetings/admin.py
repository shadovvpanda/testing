from django import forms
from django.contrib import admin
from unfold.admin import ModelAdmin
from unfold.contrib.forms.widgets import WysiwygWidget
from .models import Meeting, MeetingNote


class MeetingNoteForm(forms.ModelForm):
    class Meta:
        model = MeetingNote
        fields = "__all__"
        widgets = {"description": WysiwygWidget()}


class MeetingNoteInline(admin.TabularInline):
    model = MeetingNote
    form = MeetingNoteForm
    extra = 0


@admin.register(Meeting)
class MeetingAdmin(ModelAdmin):
    list_display = ["title", "category", "scheduled_at", "end_at", "location", "status", "created_by"]
    list_filter = ["status", "category", "scheduled_at"]
    readonly_fields = ["created_by"]
    inlines = [MeetingNoteInline]
    actions = ["publish_selected"]

    def get_changeform_initial_data(self, request):
        return {"created_by": request.user.pk}

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        for obj in formset.deleted_objects:
            obj.delete()
        for instance in instances:
            if isinstance(instance, MeetingNote) and not instance.pk:
                instance.uploaded_by = request.user
            instance.save()
        formset.save_m2m()

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == "description":
            kwargs["widget"] = WysiwygWidget()
        return super().formfield_for_dbfield(db_field, request, **kwargs)

    @admin.action(description="Publish selected meetings")
    def publish_selected(self, request, queryset):
        updated = queryset.update(status=Meeting.PUBLISHED)
        self.message_user(request, f"{updated} meeting(s) published.")


@admin.register(MeetingNote)
class MeetingNoteAdmin(ModelAdmin):
    form = MeetingNoteForm
    list_display = ["title", "meeting", "uploaded_by", "uploaded_at"]
    readonly_fields = ["uploaded_by"]

    def get_changeform_initial_data(self, request):
        return {"uploaded_by": request.user.pk}

    def save_model(self, request, obj, form, change):
        if not change:
            obj.uploaded_by = request.user
        super().save_model(request, obj, form, change)
