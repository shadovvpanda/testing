from django.db import models
from django.conf import settings


class MemberQuestion(models.Model):
    PENDING = "pending"
    ANSWERED = "answered"
    STATUS_CHOICES = [
        (PENDING, "Pending"),
        (ANSWERED, "Answered"),
    ]

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="submitted_questions",
    )
    question = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=PENDING,
    )
    answer = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    answered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Member question"
        verbose_name_plural = "Member questions"

    def __str__(self):
        return self.question[:50] + ("..." if len(self.question) > 50 else "")
