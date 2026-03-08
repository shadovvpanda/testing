from django.db import models
from django.conf import settings


def gallery_upload_to(instance, filename):
    from django.utils import timezone
    d = timezone.now().strftime("%Y/%m")
    return f"gallery/{d}/{filename}"


class GalleryImage(models.Model):
    image = models.ImageField(upload_to=gallery_upload_to)
    title = models.CharField(max_length=200, blank=True)
    caption = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_visible = models.BooleanField(default=True)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="uploaded_gallery_images",
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-uploaded_at"]

    def __str__(self):
        return self.title or f"Gallery image {self.pk}"
