from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.utils import timezone
from django.http import FileResponse, Http404
from .models import Meeting, MeetingNote
from .forms import MeetingForm, MeetingNoteForm


def _meeting_list_context(request):
    """Build shared context for meeting list (full page and HTMX fragment)."""
    now = timezone.now()
    upcoming = Meeting.objects.filter(status=Meeting.PUBLISHED, scheduled_at__gte=now).order_by("scheduled_at")[:30]
    past = Meeting.objects.filter(status=Meeting.PUBLISHED, scheduled_at__lt=now).order_by("-scheduled_at")[:20]
    for meeting in list(upcoming) + list(past):
        raw = (meeting.description or "").strip()
        meeting.description_list = [line.strip() for line in raw.split("\n") if line.strip()]
    filter_val = request.GET.get("filter", "upcoming")
    active_tab = "completed" if filter_val == "completed" else "upcoming"
    return {
        "upcoming_meetings": upcoming,
        "past_meetings": past,
        "active_tab": active_tab,
    }


@login_required
def meeting_list(request):
    context = _meeting_list_context(request)
    if request.headers.get("HX-Request") == "true":
        return render(request, "meetings/partials/meeting_list_fragment.html", context)
    return render(request, "meetings/meeting_list.html", context)


@login_required
def meeting_detail(request, pk):
    # Staff can view drafts (e.g. after create/edit); others only see published
    qs = Meeting.objects.filter(pk=pk)
    if not request.user.is_staff:
        qs = qs.filter(status=Meeting.PUBLISHED)
    meeting = get_object_or_404(qs)
    notes = meeting.notes.all()
    return render(
        request,
        "meetings/meeting_detail.html",
        {"meeting": meeting, "notes": notes},
    )


@staff_member_required
def meeting_create(request):
    if request.method == "POST":
        form = MeetingForm(request.POST)
        if form.is_valid():
            meeting = form.save(commit=False)
            meeting.created_by = request.user
            meeting.save()
            messages.success(request, "Meeting created.")
            return redirect("meetings:detail", pk=meeting.pk)
    else:
        form = MeetingForm()
    return render(request, "meetings/meeting_form.html", {"form": form, "title": "New meeting"})


@staff_member_required
def meeting_edit(request, pk):
    meeting = get_object_or_404(Meeting, pk=pk)
    if request.method == "POST":
        form = MeetingForm(request.POST, instance=meeting)
        if form.is_valid():
            form.save()
            messages.success(request, "Meeting updated.")
            return redirect("meetings:detail", pk=meeting.pk)
    else:
        form = MeetingForm(instance=meeting)
    return render(
        request,
        "meetings/meeting_form.html",
        {"form": form, "meeting": meeting, "title": "Edit meeting"},
    )


@staff_member_required
def meeting_delete(request, pk):
    meeting = get_object_or_404(Meeting, pk=pk)
    if request.method == "POST":
        meeting.delete()
        messages.success(request, "Meeting deleted.")
        return redirect("meetings:list")
    return render(request, "meetings/meeting_confirm_delete.html", {"meeting": meeting})


@staff_member_required
def note_upload(request, meeting_pk):
    meeting = get_object_or_404(Meeting, pk=meeting_pk)
    if request.method == "POST":
        form = MeetingNoteForm(request.POST, request.FILES)
        if form.is_valid():
            note = form.save(commit=False)
            note.meeting = meeting
            note.uploaded_by = request.user
            note.save()
            messages.success(request, "Meeting notes uploaded.")
            return redirect("meetings:detail", pk=meeting_pk)
    else:
        form = MeetingNoteForm()
    return render(
        request,
        "meetings/note_upload.html",
        {"form": form, "meeting": meeting},
    )


@login_required
def note_download(request, meeting_pk, note_pk):
    meeting = get_object_or_404(Meeting, pk=meeting_pk)
    note = get_object_or_404(MeetingNote, pk=note_pk, meeting=meeting)
    if not note.file:
        raise Http404("File not found")
    try:
        return FileResponse(
            note.file.open("rb"),
            as_attachment=True,
            filename=note.file.name.split("/")[-1],
        )
    except Exception:
        raise Http404("File not found")