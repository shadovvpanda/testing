import json
import os
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.utils import timezone
from .models import Poll, PollOption, PollVote
from .forms import PollForm, PollOptionFormSet

# #region agent log
def _debug_log(message, data, hypothesis_id):
    try:
        path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".cursor", "debug.log")
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps({"hypothesisId": hypothesis_id, "location": "polls/views", "message": message, "data": data, "timestamp": timezone.now().isoformat()}) + "\n")
    except Exception:
        pass
# #endregion


@login_required
def poll_list(request):
    now = timezone.now()
    scheduled = Poll.objects.filter(start_at__gt=now).order_by("start_at")[:10]
    active = Poll.objects.filter(start_at__lte=now, end_at__gte=now)
    past = Poll.objects.filter(end_at__lt=now).order_by("-end_at")[:20]
    return render(
        request,
        "polls/poll_list.html",
        {"scheduled_polls": scheduled, "active_polls": active, "past_polls": past},
    )


@login_required
def poll_detail(request, pk):
    poll = get_object_or_404(Poll, pk=pk)
    user_voted = poll.user_has_voted(request.user)
    user_vote = None
    if user_voted:
        uv = poll.votes.filter(user=request.user).first()
        if uv:
            user_vote = uv.option
    return render(
        request,
        "polls/poll_detail.html",
        {"poll": poll, "user_voted": user_voted, "user_vote": user_vote},
    )


def _render_carousel_partial(request, poll, user_vote_option=None):
    """Return the poll carousel partial (for HTMX swap into #poll-carousel).
    If user_vote_option is provided (e.g. after just voting), use it so the UI shows the correct selection.
    """
    # #region agent log
    _debug_log("_render_carousel_partial", {"poll_pk": poll.pk, "user_vote_option_pk": getattr(user_vote_option, "pk", None), "carousel_index": request.POST.get("carousel_index")}, "C")
    # #endregion
    now = timezone.now()
    index = max(0, int(request.POST.get("carousel_index", 0)))
    total = max(1, int(request.POST.get("carousel_total", 1)))
    remaining_days = max(0, (poll.end_at - now).days)
    if user_vote_option is not None:
        user_vote = user_vote_option
    else:
        user_vote = None
        uv = poll.votes.filter(user=request.user).first()
        if uv:
            user_vote = uv.option
    return render(
        request,
        "core/partials/poll_carousel.html",
        {
            "poll": poll,
            "remaining_days": remaining_days,
            "index": index,
            "total": total,
            "user_vote": user_vote,
        },
    )


@login_required
def poll_vote(request, pk):
    poll = get_object_or_404(Poll, pk=pk)
    # #region agent log
    _debug_log("poll_vote entry", {"poll_pk": pk, "option_post": request.POST.get("option"), "is_active": poll.is_active, "user_has_voted": poll.user_has_voted(request.user), "method": request.method, "hx_request": request.headers.get("HX-Request")}, "A")
    # #endregion
    if not poll.is_active:
        # #region agent log
        _debug_log("poll_vote early: inactive", {"poll_pk": pk}, "B")
        # #endregion
        messages.error(request, "This poll is no longer active.")
        return redirect("polls:detail", pk=pk)
    if poll.user_has_voted(request.user):
        # #region agent log
        _debug_log("poll_vote early: already voted", {"poll_pk": pk}, "B")
        # #endregion
        messages.info(request, "You have already voted in this poll.")
        if request.headers.get("HX-Request") and request.POST.get("carousel_index") is not None:
            return _render_carousel_partial(request, poll)
        return redirect(_carousel_redirect_target(request, pk))
    option_id = request.POST.get("option")
    if not option_id:
        # #region agent log
        _debug_log("poll_vote early: no option", {"poll_pk": pk}, "B")
        # #endregion
        messages.error(request, "Please select an option.")
        if request.headers.get("HX-Request") and request.POST.get("carousel_index") is not None:
            return _render_carousel_partial(request, poll)
        return redirect(_carousel_redirect_target(request, pk))
    option = get_object_or_404(PollOption, pk=option_id, poll=poll)
    vote = PollVote.objects.create(user=request.user, poll=poll, option=option)
    # #region agent log
    _debug_log("poll_vote success", {"poll_pk": pk, "option_pk": option.pk, "option_text": option.text}, "B")
    # #endregion
    messages.success(request, "Your vote has been recorded.")
    if request.headers.get("HX-Request"):
        if request.POST.get("carousel_index") is not None:
            # Pass the option we just saved so the UI shows the correct selection (no reliance on queryset order)
            response = _render_carousel_partial(request, poll, user_vote_option=option)
            response["HX-Trigger"] = "pollVoted"
            return response
        return render(
            request,
            "polls/partials/poll_after_vote.html",
            {"poll": poll, "user_vote": option},
        )
    return redirect(_carousel_redirect_target(request, pk))


def _carousel_redirect_target(request, poll_pk):
    """If vote came from dashboard carousel (POST has carousel_index), send back to dashboard."""
    if request.POST.get("carousel_index") is not None:
        return reverse("core:dashboard")
    return reverse("polls:detail", kwargs={"pk": poll_pk})


@staff_member_required
def poll_create(request):
    if request.method == "POST":
        form = PollForm(request.POST)
        formset = PollOptionFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            poll = form.save(commit=False)
            poll.created_by = request.user
            poll.save()
            formset.instance = poll
            formset.save()
            messages.success(request, "Poll created.")
            return redirect("polls:detail", pk=poll.pk)
    else:
        form = PollForm()
        formset = PollOptionFormSet()
    return render(
        request,
        "polls/poll_form.html",
        {"form": form, "formset": formset, "title": "New poll"},
    )


@staff_member_required
def poll_edit(request, pk):
    poll = get_object_or_404(Poll, pk=pk)
    if request.method == "POST":
        form = PollForm(request.POST, instance=poll)
        formset = PollOptionFormSet(request.POST, instance=poll)
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(request, "Poll updated.")
            return redirect("polls:detail", pk=poll.pk)
    else:
        form = PollForm(instance=poll)
        formset = PollOptionFormSet(instance=poll)
    return render(
        request,
        "polls/poll_form.html",
        {"form": form, "formset": formset, "poll": poll, "title": "Edit poll"},
    )


@staff_member_required
def poll_delete(request, pk):
    poll = get_object_or_404(Poll, pk=pk)
    if request.method == "POST":
        poll.delete()
        messages.success(request, "Poll deleted.")
        return redirect("polls:list")
    return render(request, "polls/poll_confirm_delete.html", {"poll": poll})
