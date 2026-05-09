from django.contrib import admin
from .models import VisitorSession, PageView


@admin.register(VisitorSession)
class VisitorSessionAdmin(admin.ModelAdmin):
    list_display = ["ip_address", "device_type", "page_count", "visited_at", "last_active"]
    list_filter = ["device_type"]
    readonly_fields = ["visited_at", "last_active"]


@admin.register(PageView)
class PageViewAdmin(admin.ModelAdmin):
    list_display = ["page_path", "ip_address", "viewed_at"]
    readonly_fields = ["viewed_at"]
