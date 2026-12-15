"""Defensas anti-spam del formulario: turnstile, honeypot, time-trap y rate limit."""

from __future__ import annotations

import hashlib
import json
import logging
import time
import urllib.parse
import urllib.request

from django.conf import settings
from django.core import signing
from django.core.cache import cache
from django.http import HttpRequest

logger = logging.getLogger(__name__)

TS_SALT = "leads.form_ts"
MIN_SECONDS = 3
MAX_AGE_SECONDS = 7200
RATE_LIMIT_MAX = 5
RATE_LIMIT_WINDOW = 60
TURNSTILE_URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"


def client_ip(request: HttpRequest) -> str:
    forwarded = request.META.get("HTTP_CF_CONNECTING_IP") or request.META.get(
        "HTTP_X_FORWARDED_FOR", ""
    )
    if forwarded:
        return forwarded.split(",")[0].strip()
    return str(request.META.get("REMOTE_ADDR", ""))


def client_ip_hash(request: HttpRequest) -> str:
    raw = f"{client_ip(request)}:{settings.SECRET_KEY}"
    return hashlib.sha256(raw.encode()).hexdigest()


def make_form_ts(now: float | None = None) -> str:
    return str(signing.dumps(int(now if now is not None else time.time()), salt=TS_SALT))


def time_trap_ok(token: str) -> bool:
    if not token:
        return False
    try:
        ts = signing.loads(token, salt=TS_SALT, max_age=MAX_AGE_SECONDS)
    except signing.BadSignature:
        return False
    return (time.time() - float(ts)) >= MIN_SECONDS


def rate_limited(ip_hash: str) -> bool:
    key = f"leads:rl:{ip_hash}"
    count = cache.get(key)
    if count is None:
        cache.set(key, 1, RATE_LIMIT_WINDOW)
        return False
    if int(count) >= RATE_LIMIT_MAX:
        return True
    cache.set(key, int(count) + 1, RATE_LIMIT_WINDOW)
    return False


def turnstile_ok(token: str, request: HttpRequest) -> bool:
    secret = getattr(settings, "TURNSTILE_SECRET_KEY", "")
    if not secret:
        # Sin llaves configuradas (local/staging): no se exige captcha.
        return True
    if not token:
        return False
    data = urllib.parse.urlencode(
        {"secret": secret, "response": token, "remoteip": client_ip(request)}
    ).encode()
    req = urllib.request.Request(TURNSTILE_URL, data=data)
    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            payload = json.loads(response.read().decode())
    except Exception:
        logger.exception("turnstile: error consultando siteverify")
        return False
    return bool(payload.get("success"))
