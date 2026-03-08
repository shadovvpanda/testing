from django.db import models
from django.conf import settings


class Poll(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_polls",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    @property
    def is_scheduled(self):
        from django.utils import timezone
        return timezone.now() < self.start_at

    @property
    def is_active(self):
        from django.utils import timezone
        now = timezone.now()
        return self.start_at <= now <= self.end_at

    def user_has_voted(self, user):
        return self.votes.filter(user=user).exists()


class PollOption(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name="options")
    text = models.CharField(max_length=200)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.text

    @property
    def vote_count(self):
        return self.votes.count()


class PollVote(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="poll_votes",
    )
    poll = models.ForeignKey(
        Poll,
        on_delete=models.CASCADE,
        related_name="votes",
    )
    option = models.ForeignKey(
        PollOption,
        on_delete=models.CASCADE,
        related_name="votes",
    )

    class Meta:
        unique_together = [["user", "poll"]]

    def __str__(self):
        return f"{self.user} voted for {self.option}"
