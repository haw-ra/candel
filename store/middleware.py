
from django.http import HttpResponseForbidden, HttpResponse
from django.utils import timezone
from django.db.models import Q
from django.core.cache import cache

from .models import BlockedIP


class BlockedIPMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        # السماح بالوصول إلى لوحة الإدارة
        if request.path.startswith("/itcandle-control-7x9/"):
            return self.get_response(request)

        # قراءة عنوان IP
        ip_address = request.META.get("REMOTE_ADDR")

        if ip_address:

            # فحص هل العنوان محظور؟
            is_blocked = BlockedIP.objects.filter(
                ip_address=ip_address
            ).filter(
                Q(blocked_until__isnull=True) |
                Q(blocked_until__gt=timezone.now())
            ).exists()

            if is_blocked:
                return HttpResponseForbidden(
                    "عذراً، تم تقييد الوصول إلى الموقع."
                )

        return self.get_response(request)


class AdminLoginRateLimitMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        login_path = "/itcandle-control-7x9/login/"

        # تطبيق الحماية على إرسال نموذج تسجيل الدخول فقط
        if request.path == login_path and request.method == "POST":

            ip_address = request.META.get("REMOTE_ADDR")

            if ip_address:
                lock_key = f"admin_login_lock_{ip_address}"

                # إذا كان العنوان محظوراً مؤقتاً
                if cache.get(lock_key):
                    return HttpResponse(
                        "تم إيقاف محاولات تسجيل الدخول مؤقتاً. حاول بعد 15 دقيقة.",
                        status=429
                    )

        response = self.get_response(request)

        # فحص نتيجة محاولة تسجيل الدخول
        if (
            request.path == login_path
            and request.method == "POST"
            and response.status_code == 200
        ):

            ip_address = request.META.get("REMOTE_ADDR")

            if ip_address:
                attempts_key = f"admin_login_attempts_{ip_address}"
                lock_key = f"admin_login_lock_{ip_address}"

                # بدء عداد المحاولات لمدة 15 دقيقة
                cache.add(attempts_key, 0, timeout=900)

                # زيادة عدد المحاولات الفاشلة
                attempts = cache.incr(attempts_key)

                # بعد 5 محاولات فاشلة
                if attempts >= 5:
                    cache.set(lock_key, True, timeout=900)
                    cache.delete(attempts_key)

        # إذا نجح تسجيل الدخول، نمسح عداد المحاولات
        elif (
            request.path == login_path
            and request.method == "POST"
            and response.status_code in (301, 302)
        ):

            ip_address = request.META.get("REMOTE_ADDR")

            if ip_address:
                cache.delete(f"admin_login_attempts_{ip_address}")
                cache.delete(f"admin_login_lock_{ip_address}")

        return response
