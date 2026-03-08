from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Notification


@admin.register(Notification)
class NotificationAdmin(ModelAdmin):
    list_display = ["title", "user", "read", "created_at"]
    list_filter = ["read", "created_at"]
    search_fields = ["title", "message"]
