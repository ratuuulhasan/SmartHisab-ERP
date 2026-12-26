import os
from pathlib import Path

SHOP_WALLETS_ENABLED = os.environ.get("SHOP_WALLETS_ENABLED") == "1"
MFA_MASTER_KEY = os.environ.get('MFA_MASTER_KEY', '')
BASE_DIR = Path(__file__).resolve().parents[2]
SUBSCRIPTION_SANDBOX_BUSINESS = os.getenv("SUBSCRIPTION_SANDBOX_BUSINESS", "")
SUBSCRIPTION_SANDBOX_ORIGIN = os.getenv("SUBSCRIPTION_SANDBOX_ORIGIN", "")
BKASH_SANDBOX_SECRETS = tuple(os.getenv("BKASH_SANDBOX_" + key, "") for key in
                              ("APP_KEY", "APP_SECRET", "USERNAME", "PASSWORD"))
SUBSCRIPTION_SANDBOX_SECRETS = {
    name: (os.getenv(prefix + "_STORE", ""), os.getenv(prefix + "_SECRET", ""),
           os.getenv(prefix + "_RELAY_KEY", ""))
    for name, prefix in (("sslcommerz", "SSL_SANDBOX"), ("aamarpay", "AAMAR_SANDBOX"))
}
INSTALLED_APPS = [
    "django.contrib.auth", "django.contrib.contenttypes", "django.contrib.sessions",
    "django.contrib.staticfiles", "rest_framework", "apps.authentication", "apps.tenants", "apps.subscriptions",
    "apps.catalogue",
    "apps.trading",
    "apps.pos",
    "apps.corrections",
    "apps.accounting",
    "apps.engagement",
    "apps.integrations",
    "apps.industry",
    "apps.website",
    "apps.signup",
    "apps.onboarding",
]
REQUIRE_VERIFIED_TRIAL = False
ENABLE_PROVIDER_SIMULATIONS = True
REQUIRE_ENROLLMENT_APPROVAL = False
ENROLLMENT_APPROVAL = ""
TRUSTED_PROXY_IPS = set()
MIDDLEWARE = [
    "config.operations.boundary",
    "apps.website.seo.indexing_policy",
    "django.middleware.security.SecurityMiddleware", "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware", "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware", "apps.authentication.mfa.enforce", "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates",
              "DIRS": [BASE_DIR / "templates"], "APP_DIRS": True,
              "OPTIONS": {"context_processors": ["django.template.context_processors.request",
                                                  "django.contrib.auth.context_processors.auth",
                                                  "apps.subscriptions.branding.platform_brand"]}}]
AUTH_USER_MODEL = "authentication.User"
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation." + name} for name in
    ("UserAttributeSimilarityValidator", "MinimumLengthValidator", "CommonPasswordValidator", "NumericPasswordValidator")
]
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
TIME_ZONE = "Asia/Dhaka"
USE_TZ = True
LANGUAGES = [("en", "English"), ("bn", "Bangla")]
LANGUAGE_CODE = "en"
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
LOGIN_URL = "/accounts/login/"
ENGAGEMENT_EMAIL_ADAPTER = os.environ.get("ENGAGEMENT_EMAIL_ADAPTER","mock")
ENGAGEMENT_SMS_ADAPTER = os.environ.get("ENGAGEMENT_SMS_ADAPTER","mock")
SIGNUP_VERIFY_PHONE = os.environ.get("SIGNUP_VERIFY_PHONE", "0") == "1"
SIGNUP_SMS_ADAPTER = os.environ.get("SIGNUP_SMS_ADAPTER", "")
EMAIL_TIMEOUT = 15
ENGAGEMENT_PUBLIC_ORIGIN = os.environ.get("ENGAGEMENT_PUBLIC_ORIGIN","")
LOGIN_REDIRECT_URL = "workspace:home"
LOGOUT_REDIRECT_URL = LOGIN_URL
PASSWORD_RESET_TIMEOUT = 3600
SESSION_COOKIE_AGE = 8 * 3600
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.SessionAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "EXCEPTION_HANDLER": "config.api_errors.handle_exception",
}


def postgres(sslmode):
    return {"ENGINE": "django.db.backends.postgresql", "NAME": os.environ["PGDATABASE"],
            "USER": os.environ["PGUSER"], "PASSWORD": os.environ["PGPASSWORD"],
            "HOST": os.environ["PGHOST"], "PORT": os.environ.get("PGPORT", "5432"),
            "OPTIONS": {"sslmode": sslmode}}
