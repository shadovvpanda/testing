from django.contrib import admin
from django.utils import timezone
from unfold.admin import ModelAdmin
from django.shortcuts import redirect
from django.urls import reverse, path
from django.conf import settings
from django.template.loader import render_to_string
from django.core.mail import EmailMultiAlternatives
from datetime import datetime

from .models import MemberQuestion
from faq.models import FAQ


@admin.register(MemberQuestion)
class MemberQuestionAdmin(ModelAdmin):

    list_display = ["question_preview", "author", "author_email", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["question", "author__username"]
    readonly_fields = ["created_at", "author"]

    actions = ["mark_as_answered"]

    save_as = False

    # ------------------------------------------------
    # Rename buttons
    # ------------------------------------------------

    def change_view(self, request, object_id, form_url="", extra_context=None):

        extra_context = extra_context or {}

        extra_context["show_save_and_add_another"] = False
        extra_context["save_button_text"] = "Save and Notify"
        extra_context["save_continue_text"] = "Save as Draft"

        extra_context["convert_to_faq_url"] = (
            f"/admin/questions/memberquestion/{object_id}/convert-to-faq/"
        )

        return super().change_view(request, object_id, form_url, extra_context)

    def get_changeform_initial_data(self, request):
        return {"author": request.user.pk}

    def save_model(self, request, obj, form, change):

        if not change:
            obj.author = request.user

        super().save_model(request, obj, form, change)

    # ------------------------------------------------
    # Handle button actions
    # ------------------------------------------------

    def response_change(self, request, obj):

        # Save and Notify
        if "_save" in request.POST:

            if obj.author and obj.author.email:

                html_content = render_to_string(
                    "emails/question_answer.html",
                    {
                        "username": obj.author.username,
                        "question": obj.question,
                        "answer": obj.answer,
                        "year": datetime.now().year,
                    },
                )

                email = EmailMultiAlternatives(
                    subject="Your question has been answered",
                    body="Your question has been answered. Please view this email in HTML format.",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[obj.author.email],
                )

                email.attach_alternative(html_content, "text/html")
                email.send()

                obj.status = MemberQuestion.ANSWERED
                obj.answered_at = timezone.now()
                obj.save()

            self.message_user(request, "Answer saved and email sent to user.")

            return redirect("admin:questions_memberquestion_changelist")

        # Convert to FAQ
        if "_convert_to_faq" in request.POST:

            url = (
                reverse("admin:faq_faq_add")
                + f"?question={obj.question}&answer={obj.answer}"
            )

            return redirect(url)

        return super().response_change(request, obj)

    # ------------------------------------------------
    # Convert to FAQ button URL
    # ------------------------------------------------

    def get_urls(self):

        urls = super().get_urls()

        custom_urls = [
            path(
                "<int:question_id>/convert-to-faq/",
                self.admin_site.admin_view(self.convert_to_faq),
                name="convert_to_faq",
            ),
        ]

        return custom_urls + urls

    def convert_to_faq(self, request, question_id):

        question = MemberQuestion.objects.get(pk=question_id)

        url = (
            reverse("admin:faq_faq_add")
            + f"?question={question.question}&answer={question.answer}"
        )

        return redirect(url)

    # ------------------------------------------------
    # Display helpers
    # ------------------------------------------------

    @admin.display(description="Question")
    def question_preview(self, obj):

        return obj.question[:80] + ("..." if len(obj.question) > 80 else "")

    @admin.display(description="Email")
    def author_email(self, obj):

        if obj.author:
            return obj.author.email

        return "-"

    @admin.action(description="Mark as answered")
    def mark_as_answered(self, request, queryset):

        updated = queryset.update(
            status=MemberQuestion.ANSWERED,
            answered_at=timezone.now(),
        )

        self.message_user(request, f"{updated} question(s) marked as answered.")