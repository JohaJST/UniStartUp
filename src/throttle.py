"""
Ограничение частоты запросов (защита от подбора паролей и спама).

Счётчики лежат в кэше Django (в проде — общая таблица БД, поэтому лимит
действует на все процессы gunicorn сразу).
"""

import hashlib
import ipaddress

from django.conf import settings
from django.core.cache import cache


def _network_key(ip):
    """IPv6 считаем по сети /64: у одного клиента их миллиарды, иначе лимит обходится сменой адреса."""
    try:
        addr = ipaddress.ip_address(ip)
    except ValueError:
        return ip
    if addr.version == 6:
        if addr.ipv4_mapped:
            return str(addr.ipv4_mapped)
        return str(ipaddress.ip_network(f"{addr}/64", strict=False))
    return str(addr)


def client_ip(request):
    """
    IP клиента. За прокси (DJANGO_BEHIND_PROXY=1) берём запись, добавленную
    нашим nginx, — NUM_PROXIES-ю с конца X-Forwarded-For: левые записи клиент
    может подделать, правые добавляют доверенные прокси.
    """
    if getattr(settings, "BEHIND_PROXY", False):
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
        parts = [p.strip() for p in forwarded.split(",") if p.strip()]
        n = max(1, getattr(settings, "NUM_PROXIES", 1))
        if len(parts) >= n:
            return _network_key(parts[-n])
    return _network_key(request.META.get("REMOTE_ADDR", "unknown"))


def hit(scope, identity, limit, window):
    """
    Засчитывает обращение. Возвращает True, если лимит (limit за window секунд)
    ещё не превышен. Идентификатор хэшируется, чтобы не хранить его в кэше открыто.
    """
    digest = hashlib.sha256(str(identity).encode("utf-8")).hexdigest()[:32]
    key = f"throttle:{scope}:{digest}"
    if cache.add(key, 1, window):
        return True
    try:
        return cache.incr(key) <= limit
    except ValueError:  # ключ истёк между add и incr
        cache.add(key, 1, window)
        return True


class AdminLoginThrottleMiddleware:
    """Ограничивает POST на вход в админку: по IP и по имени пользователя."""

    IP_LIMIT = 10          # попыток с одного IP
    USER_LIMIT = 20        # попыток на одно имя (с любых IP)
    WINDOW = 15 * 60       # секунд

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        login_path = "/" + settings.ADMIN_URL + "login/"
        if request.method == "POST" and request.path == login_path:
            username = request.POST.get("username", "").strip().lower()[:150]
            ok_ip = hit("admin-ip", client_ip(request), self.IP_LIMIT, self.WINDOW)
            ok_user = hit("admin-user", username, self.USER_LIMIT, self.WINDOW) if username else True
            if not (ok_ip and ok_user):
                from core.error_views import too_many_requests  # поздний импорт: нет цикла src <-> core

                return too_many_requests(request, retry_after=self.WINDOW)
        return self.get_response(request)
