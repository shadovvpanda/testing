from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Topic, Thread, Reply


class ThreadInline(admin.TabularInline):
    model = Thread
    extra = 0


@admin.register(Topic)
class TopicAdmin(ModelAdmin):
    list_display = ["name", "slug"]
    prepopulated_fields = {"slug": ["name"]}


class ReplyInline(admin.TabularInline):
    model = Reply
    extra = 0


@admin.register(Thread)
class ThreadAdmin(ModelAdmin):
    list_display = ["title", "topic", "author", "pinned", "locked", "created_at"]
    list_filter = ["pinned", "locked", "topic"]
    readonly_fields = ["author"]
    inlines = [ReplyInline]

    def get_changeform_initial_data(self, request):
        return {"author": request.user.pk}

    def save_model(self, request, obj, form, change):
        if not change:
            obj.author = request.user
        super().save_model(request, obj, form, change)

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        for obj in formset.deleted_objects:
            obj.delete()
        for instance in instances:
            if isinstance(instance, Reply) and not instance.pk:
                instance.author = request.user
            instance.save()
        formset.save_m2m()
