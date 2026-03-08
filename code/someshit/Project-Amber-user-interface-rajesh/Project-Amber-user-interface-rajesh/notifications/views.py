from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from .models import Notification


@login_required
def inbox(request):
    notifications = Notification.objects.filter(user=request.user)[:50]
    return render(
        request,
        "notifications/inbox.html",
        {"notifications": notifications},
    )


@login_required
def mark_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.read = True
    notification.save()
    if request.headers.get("HX-Request"):
        return render(
            request,
            "notifications/partials/notification_item.html",
            {"notification": notification},
        )
    next_url = request.GET.get("next") or request.POST.get("next") or "notifications:inbox"
    return redirect(next_url)


@login_required
def mark_all_read(request):
    if request.method != "POST":
        return redirect("notifications:inbox")
    Notification.objects.filter(user=request.user, read=False).update(read=True)
    if request.headers.get("HX-Request"):
        return HttpResponse("", status=204)
    messages.success(request, "All notifications marked as read.")
    return redirect("notifications:inbox")
