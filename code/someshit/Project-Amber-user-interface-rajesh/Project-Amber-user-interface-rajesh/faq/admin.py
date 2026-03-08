from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import FAQ, UserQuestion


@admin.register(FAQ)
class FAQAdmin(ModelAdmin):
    list_display = ["question", "category", "order"]
    list_filter = ["category"]
    search_fields = ["question", "answer"]


@admin.register(UserQuestion)
class UserQuestionAdmin(ModelAdmin):
    list_display = ["question", "is_answered", "created_at"]
    list_filter = ["is_answered"]
    search_fields = ["question", "answer"]

def get_changeform_initial_data(self, request):
    return {
        "question": request.GET.get("question", ""),
        "answer": request.GET.get("answer", ""),
    }