from django.db import models
from django.conf import settings


def document_upload_to(instance, filename):
    from django.utils import timezone
    d = timezone.now().strftime("%Y/%m/%d")
    return f"documents/{d}/{filename}"


class Document(models.Model):
    ACCESS_PUBLIC = "public"
    ACCESS_RESTRICTED = "restricted"
    ACCESS_CHOICES = [
        (ACCESS_PUBLIC, "Public (all authenticated users)"),
        (ACCESS_RESTRICTED, "Restricted (specific users/groups)"),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to=document_upload_to)
    category = models.CharField(
        max_length=100,
        blank=True,
        help_text="Free-text label for grouping and filtering in admin (e.g. 'Policies', 'Forms').",
    )
    access_level = models.CharField(
        max_length=20,
        choices=ACCESS_CHOICES,
        default=ACCESS_PUBLIC,
    )
    allowed_users = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="allowed_documents",
        blank=True,
    )
    allowed_groups = models.ManyToManyField(
        "auth.Group",
        related_name="allowed_documents",
        blank=True,
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="uploaded_documents",
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return self.title

    def user_can_access(self, user):
        if not user or not user.is_authenticated:
            return False
        if user.is_staff:
            return True
        if self.access_level == self.ACCESS_PUBLIC:
            return True
        if self.access_level == self.ACCESS_RESTRICTED:
            if self.allowed_users.filter(pk=user.pk).exists():
                return True
            if user.groups.filter(pk__in=self.allowed_groups.values_list("pk", flat=True)).exists():
                return True
        return False
