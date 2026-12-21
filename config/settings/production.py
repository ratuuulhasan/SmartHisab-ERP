from django.core.exceptions import ImproperlyConfigured
from .base import *

SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
if len(MFA_MASTER_KEY) < 50 or len(set(MFA_MASTER_KEY)) < 16 or MFA_MASTER_KEY == SECRET_KEY:
    raise ImproperlyConfigured("Configure a strong independent MFA_MASTER_KEY.")
ALLOWED_HOSTS = [h.strip() for h in os.environ["DJANGO_ALLOWED_HOSTS"].split(",") if h.strip()]
if (len(SECRET_KEY) < 50 or len(set(SECRET_KEY)) < 5 or SECRET_KEY.startswith("django-insecure-")
        or not ALLOWED_HOSTS or any("*" in host or host.startswith(".") or "/" in host for host in ALLOWED_HOSTS)):
    raise ImproperlyConfigured("Configure a strong secret and explicit host names.")
PUBLIC_ORIGIN = "https://" + ALLOWED_HOSTS[0]
REQUIRE_VERIFIED_TRIAL = True
ENABLE_PROVIDER_SIMULATIONS = False
REQUIRE_ENROLLMENT_APPROVAL = True
ENROLLMENT_APPROVAL = os.environ.get("DJANGO_ENROLLMENT_APPROVAL", "").strip()
DATABASES = {"default": postgres("verify-full")}
if not all(os.environ.get(key, "").strip() for key in ("PGDATABASE", "PGUSER", "PGPASSWORD", "PGHOST",
                                                      "EMAIL_HOST", "DEFAULT_FROM_EMAIL")):
    raise ImproperlyConfigured("Complete PostgreSQL and mail configuration.")
if os.environ["PGHOST"].startswith("/"):
    raise ImproperlyConfigured("Provide the certificate hostname for PostgreSQL TLS.")
DATABASES["default"]["OPTIONS"]["connect_timeout"] = 10
if os.environ.get("PGSSLROOTCERT"):
    DATABASES["default"]["OPTIONS"]["sslrootcert"] = os.environ["PGSSLROOTCERT"]


def storage_root(key, default):
    path = Path(os.environ.get(key) or BASE_DIR / default)
    if not path.is_absolute():
        raise ImproperlyConfigured(f"{key} must be an absolute path.")
    return path.resolve()


STATIC_ROOT = storage_root("DJANGO_STATIC_ROOT", "staticfiles")
MEDIA_ROOT = storage_root("DJANGO_PRIVATE_MEDIA_ROOT", "private_media")
if STATIC_ROOT == MEDIA_ROOT or STATIC_ROOT in MEDIA_ROOT.parents or MEDIA_ROOT in STATIC_ROOT.parents:
    raise ImproperlyConfigured("Static and private media directories must be separate.")
for root in (STATIC_ROOT, MEDIA_ROOT):
    if root == BASE_DIR or root in BASE_DIR.parents or any(
            root == source or source in root.parents for source in STATICFILES_DIRS):
        raise ImproperlyConfigured("Choose dedicated storage outside source static directories.")
FILE_UPLOAD_PERMISSIONS = 0o600
FILE_UPLOAD_DIRECTORY_PERMISSIONS = 0o700
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
                    "OPTIONS": {"file_permissions_mode": 0o644, "directory_permissions_mode": 0o755}},
}
if os.environ.get("DJANGO_TRUST_PROXY_HTTPS") == "1":
    from ipaddress import ip_address
    try:
        TRUSTED_PROXY_IPS = {str(ip_address(ip.strip())) for ip in
                             os.environ.get("DJANGO_TRUSTED_PROXY_IPS", "").split(",") if ip.strip()}
    except ValueError as exc:
        raise ImproperlyConfigured("Invalid trusted proxy IP address.") from exc
    if not TRUSTED_PROXY_IPS:
        raise ImproperlyConfigured("List trusted proxy IP addresses before trusting forwarded HTTPS.")
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
DEBUG = False
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = os.environ.get("DJANGO_HSTS_SUBDOMAINS") == "1"
SECURE_HSTS_PRELOAD = False
EMAIL_HOST = os.environ["EMAIL_HOST"]
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
DEFAULT_FROM_EMAIL = os.environ["DEFAULT_FROM_EMAIL"]

# The hosting operator routes sanitized stderr to the alerting service.
# Never mail raw Django tracebacks or log reset URLs and provider callback data.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"safe": {"()": "config.safe_logging.EventFormatter"}},
    "handlers": {"safe": {"class": "logging.StreamHandler", "formatter": "safe", "level": "INFO"}},
    "root": {"handlers": ["safe"], "level": "WARNING"},
    "loggers": {
        name: {"handlers": ["safe"], "level": "WARNING", "propagate": False}
        for name in ("django", "django.server")
    } | {"smarthisab.operations": {"handlers": ["safe"], "level": "INFO", "propagate": False}},
}
