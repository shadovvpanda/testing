from django.shortcuts import redirect, render
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.urls import reverse

from meetings.models import Meeting
from polls.models import Poll
from notifications.models import Notification
from notices.models import Notice
from .models import GalleryImage


class CustomLoginView(LoginView):
    def get_success_url(self):
        if self.request.user.is_staff:
            return reverse("admin:index")
        return super().get_success_url()

def home(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect("admin:index")
        return redirect("core:dashboard")
    return render(request, "core/home.html")


@login_required
def dashboard(request):
    now = timezone.now()
    upcoming = Meeting.objects.filter(scheduled_at__gte=now).order_by("scheduled_at")[:30]
    notices = Notice.objects.filter(status=Notice.PUBLISHED)
    notifications = Notification.objects.filter(user=request.user)[:50]

    ctx = {"upcoming_meetings": upcoming, "notices": notices, "notifications": notifications}
    if request.headers.get("HX-Request") == "true":
        return render(request, "core/partials/dashboard_fragment.html", ctx)
    return render(request, "core/dashboard.html", ctx)


@login_required
def poll_carousel(request):
    import json
    import os
    index = int(request.GET.get("index", 0))
    now = timezone.now()
    polls = list(Poll.objects.filter(start_at__lte=now, end_at__gte=now))
    # #region agent log
    try:
        path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".cursor", "debug.log")
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps({"hypothesisId": "D", "location": "core/views:poll_carousel", "message": "poll_carousel", "data": {"index_get": index, "active_count": len(polls), "poll_pks": [p.pk for p in polls]}, "timestamp": now.isoformat()}) + "\n")
    except Exception:
        pass
    # #endregion
    if not polls:
        return render(request, "core/partials/poll_carousel_empty.html")

    index = max(0, min(index, len(polls) - 1))
    poll = polls[index]
    end_at = poll.end_at
    remaining_days = max(0, (end_at - now).days)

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
            "total": len(polls),
            "user_vote": user_vote,
        },
    )


@login_required
def gallery_list(request):
    images = GalleryImage.objects.filter(is_visible=True).order_by("order", "-uploaded_at")
    return render(request, "core/gallery_list.html", {"images": images})
