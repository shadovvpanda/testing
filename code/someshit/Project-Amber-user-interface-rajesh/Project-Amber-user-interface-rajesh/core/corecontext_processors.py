from django.utils import timezone

from meetings.models import Meeting
from polls.models import Poll


def sidebar_upcoming_meetings(request):
    """Provide upcoming meetings for the sidebar (next 5 published)."""
    if request.user.is_authenticated:
        now = timezone.now()
        meetings = Meeting.objects.filter(
            status=Meeting.PUBLISHED,
            scheduled_at__gte=now,
        ).order_by("scheduled_at")[:5]
        return {"sidebar_upcoming_meetings": meetings}
    return {"sidebar_upcoming_meetings": []}


def _sidebar_poll_data(poll, user):
    """Build options + percentages and user vote state for one poll."""
    options = list(poll.options.all())
    counts = [opt.votes.count() for opt in options]
    total = sum(counts)
    options_with_pct = [
        {"option": opt, "count": c, "percentage": round((c / total * 100) if total else 0, 1)}
        for opt, c in zip(options, counts)
    ]
    user_voted = poll.user_has_voted(user)
    user_vote_option = None
    if user_voted:
        uv = poll.votes.filter(user=user).first()
        if uv:
            user_vote_option = uv.option
    return {
        "poll": poll,
        "options": options_with_pct,
        "total_votes": total,
        "user_has_voted": user_voted,
        "user_vote_option": user_vote_option,
    }


def sidebar_active_poll(request):
    """Provide active poll(s) for the sidebar with options and vote percentages."""
    if not request.user.is_authenticated:
        return {
            "sidebar_active_poll": None,
            "sidebar_poll_total_votes": 0,
            "sidebar_poll_options": [],
            "sidebar_active_polls": [],
            "sidebar_poll_index": 0,
            "sidebar_poll_total": 0,
            "sidebar_poll_user_voted": False,
            "sidebar_poll_user_vote_option": None,
        }
    now = timezone.now()
    active_polls = list(
        Poll.objects.filter(start_at__lte=now, end_at__gte=now).order_by("start_at")
    )
    # Unanswered / unvoted polls first, then by start_at
    user = request.user
    active_polls.sort(key=lambda p: (p.user_has_voted(user), p.start_at))
    if not active_polls:
        return {
            "sidebar_active_poll": None,
            "sidebar_poll_total_votes": 0,
            "sidebar_poll_options": [],
            "sidebar_active_polls": [],
            "sidebar_poll_index": 0,
            "sidebar_poll_total": 0,
            "sidebar_poll_user_voted": False,
            "sidebar_poll_user_vote_option": None,
        }
    poll = active_polls[0]
    total_count = len(active_polls)
    data = _sidebar_poll_data(poll, request.user)
    return {
        "sidebar_active_poll": poll,
        "sidebar_poll_total_votes": data["total_votes"],
        "sidebar_poll_options": data["options"],
        "sidebar_active_polls": active_polls,
        "sidebar_poll_index": 0,
        "sidebar_poll_total": total_count,
        "sidebar_poll_user_voted": data["user_has_voted"],
        "sidebar_poll_user_vote_option": data["user_vote_option"],
        "sidebar_poll_has_prev": False,
        "sidebar_poll_has_next": total_count > 1,
        "sidebar_poll_prev_index": 0,
        "sidebar_poll_next_index": 1,
    }