"""
Dashboard callback for Unfold admin index. Injects draft/review counts,
pending member questions, and quick links into the admin dashboard template.
"""
from django.urls import reverse

from notices.models import Notice
from meetings.models import Meeting
from questions.models import MemberQuestion


def dashboard_callback(request, context):
    draft_notices = Notice.objects.filter(status=Notice.DRAFT).order_by("-created_at")[:10]
    draft_meetings = Meeting.objects.filter(status=Meeting.DRAFT).order_by("-created_at")[:10]
    pending_questions = MemberQuestion.objects.filter(status=MemberQuestion.PENDING).order_by("-created_at")[:10]

    draft_notices_count = Notice.objects.filter(status=Notice.DRAFT).count()
    draft_meetings_count = Meeting.objects.filter(status=Meeting.DRAFT).count()
    pending_questions_count = MemberQuestion.objects.filter(status=MemberQuestion.PENDING).count()

    context.update({
        "draft_notices": draft_notices,
        "draft_meetings": draft_meetings,
        "pending_questions": pending_questions,
        "draft_notices_count": draft_notices_count,
        "draft_meetings_count": draft_meetings_count,
        "pending_questions_count": pending_questions_count,
        "draft_notices_changelist_url": reverse("admin:notices_notice_changelist") + "?status__exact=draft",
        "draft_meetings_changelist_url": reverse("admin:meetings_meeting_changelist") + "?status__exact=draft",
        "pending_questions_changelist_url": reverse("admin:questions_memberquestion_changelist") + "?status__exact=pending",
    })
    return context
