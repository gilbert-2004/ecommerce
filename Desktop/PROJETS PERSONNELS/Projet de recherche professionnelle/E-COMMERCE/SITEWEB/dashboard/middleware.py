from django.utils import timezone


EXCLUDED_PATHS = ["/admin/", "/static/", "/media/", "/favicon.ico"]


def _get_device_type(user_agent):
    ua = user_agent.lower()
    if any(kw in ua for kw in ["ipad", "tablet", "android 3", "android 4"]):
        return "tablet"
    if any(kw in ua for kw in ["mobile", "android", "iphone", "ipod", "blackberry", "windows phone"]):
        return "mobile"
    return "desktop"


def _get_client_ip(request):
    x_forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded:
        return x_forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "")


class VisitorTrackingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        path = request.path
        if any(path.startswith(ex) for ex in EXCLUDED_PATHS):
            return response

        if request.method != "GET":
            return response

        try:
            from dashboard.models import VisitorSession, PageView

            ip = _get_client_ip(request)
            ua = request.META.get("HTTP_USER_AGENT", "")
            device = _get_device_type(ua)
            referrer = request.META.get("HTTP_REFERER", "")[:500]
            session_key = request.session.session_key

            if not session_key:
                request.session.create()
                session_key = request.session.session_key

            session, created = VisitorSession.objects.get_or_create(
                session_key=session_key,
                defaults={
                    "ip_address": ip or None,
                    "user_agent": ua[:500],
                    "device_type": device,
                    "referrer": referrer,
                },
            )

            if not created:
                VisitorSession.objects.filter(pk=session.pk).update(
                    last_active=timezone.now(),
                    page_count=session.page_count + 1,
                )

            PageView.objects.create(
                session=session,
                ip_address=ip or None,
                page_path=path,
                referrer=referrer,
            )
        except Exception:
            pass

        return response
