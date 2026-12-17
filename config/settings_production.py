import os

from django.core.exceptions import ImproperlyConfigured

_secret_key = os.environ.get("DJANGO_SECRET_KEY")
if _secret_key is None or not _secret_key.strip():
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY must be set when using production settings."
    )

from .settings import *


def _env_list(name, *, allow_empty=False):
    value = os.environ.get(name)
    if value is None:
        if allow_empty:
            return []
        raise ImproperlyConfigured(f"{name} must be set for production settings.")

    if not value.strip():
        if allow_empty:
            return []
        raise ImproperlyConfigured(f"{name} must be set for production settings.")

    values = [item.strip() for item in value.split(",") if item.strip()]
    if not values and not allow_empty:
        raise ImproperlyConfigured(f"{name} must contain at least one value.")
    return values


def _env_bool(name, *, default=False):
    value = os.environ.get(name)
    if value is None:
        return default

    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ImproperlyConfigured(f"{name} must be a boolean value.")


DEBUG = False
SECRET_KEY = _secret_key
ALLOWED_HOSTS = _env_list("DJANGO_ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = _env_list(
    "DJANGO_CSRF_TRUSTED_ORIGINS",
    allow_empty=True,
)

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

SECURE_SSL_REDIRECT = _env_bool("DJANGO_SECURE_SSL_REDIRECT", default=False)
SECURE_HSTS_SECONDS = 0
