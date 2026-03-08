from .models import Notification


def notification_count(request):
    if request.user.is_authenticated:
        count = Notification.objects.filter(user=request.user, read=False).count()
        return {"notification_unread_count": count}
    return {"notification_unread_count": 0}
