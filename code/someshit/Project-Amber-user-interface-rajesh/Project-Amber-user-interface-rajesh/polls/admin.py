from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Poll, PollOption, PollVote


class PollOptionInline(admin.TabularInline):
    model = PollOption
    extra = 1


@admin.register(Poll)
class PollAdmin(ModelAdmin):
    list_display = ["title", "start_at", "end_at", "created_by"]
    list_filter = ["start_at", "end_at"]
    readonly_fields = ["created_by"]
    inlines = [PollOptionInline]

    def get_changeform_initial_data(self, request):
        return {"created_by": request.user.pk}

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(PollVote)
class PollVoteAdmin(ModelAdmin):
    list_display = ["user", "poll", "option"]
