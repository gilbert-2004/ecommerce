from django.db import models


class VisitorSession(models.Model):
    DEVICE_CHOICES = [
        ("mobile", "Mobile"),
        ("tablet", "Tablette"),
        ("desktop", "Ordinateur"),
        ("unknown", "Inconnu"),
    ]

    session_key = models.CharField(max_length=100, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    device_type = models.CharField(max_length=20, choices=DEVICE_CHOICES, default="unknown")
    referrer = models.URLField(blank=True, max_length=500)
    country = models.CharField(max_length=100, blank=True)
    visited_at = models.DateTimeField(auto_now_add=True)
    last_active = models.DateTimeField(auto_now=True)
    page_count = models.PositiveIntegerField(default=1)

    class Meta:
        verbose_name = "Session visiteur"
        verbose_name_plural = "Sessions visiteurs"
        ordering = ["-visited_at"]

    def __str__(self):
        return f"Visite {self.ip_address} — {self.visited_at.strftime('%d/%m/%Y %H:%M')}"

    @property
    def duration_minutes(self):
        delta = self.last_active - self.visited_at
        return int(delta.total_seconds() / 60)


class PageView(models.Model):
    session = models.ForeignKey(VisitorSession, on_delete=models.CASCADE, related_name="page_views", null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    page_path = models.CharField(max_length=500)
    page_title = models.CharField(max_length=200, blank=True)
    referrer = models.CharField(max_length=500, blank=True)
    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Vue de page"
        verbose_name_plural = "Vues de pages"
        ordering = ["-viewed_at"]

    def __str__(self):
        return f"{self.page_path} — {self.viewed_at.strftime('%d/%m/%Y %H:%M')}"
