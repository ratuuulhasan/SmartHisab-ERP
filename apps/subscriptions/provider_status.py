"""Read-only operator indicators. Return only fixed labels and status codes."""
import re
from urllib.parse import urlsplit

from django.conf import settings


def populated(value):
    return isinstance(value, str) and bool(value.strip())


def presence(*values):
    seen = sum(map(populated, values))
    return "present" if seen == len(values) else "partial" if seen else "absent"


def adapter(value):
    if not populated(value):
        return "absent"
    parts = value.split(".")
    return "present" if len(parts) > 1 and all(p.isidentifier() for p in parts) else "partial"


def campaign_origin():
    try:
        url = urlsplit(settings.ENGAGEMENT_PUBLIC_ORIGIN.rstrip("/"))
        return (url.scheme == "https" and url.hostname and not url.username and
                not url.path and not url.query and not url.fragment)
    except ValueError:
        return False


def campaign(mode, dependency):
    if mode == "mock":
        return "mock"
    if not populated(mode):
        return "absent"
    return "present" if campaign_origin() and dependency == "present" else "partial"


def smtp():
    host = settings.EMAIL_HOST
    user, password = settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD
    if not populated(host) or host.strip().lower() in {"localhost", "127.0.0.1", "::1"}:
        return "partial" if populated(user) or populated(password) else "local"
    if not 1 <= settings.EMAIL_PORT <= 65535 or populated(user) != populated(password):
        return "partial"
    return "present"


def sandbox():
    business = settings.SUBSCRIPTION_SANDBOX_BUSINESS
    origin = settings.SUBSCRIPTION_SANDBOX_ORIGIN
    scope = presence(business, origin)
    if scope == "present" and not (re.fullmatch(r"[1-9][0-9]{0,17}", business)
                                    and re.fullmatch(r"https://[A-Za-z0-9.-]+", origin)):
        scope = "partial"
    yield "Sandbox business and HTTPS origin", "পরীক্ষার ব্যবসা ও HTTPS ঠিকানা", scope
    keys = settings.BKASH_SANDBOX_SECRETS
    status = presence(*keys) if len(keys) == 4 else "partial"
    if status == "present":
        if not all(re.fullmatch(r"[!-~]{1,512}", key) for key in keys):
            status = "partial"
        elif settings.DEBUG:
            status = "debug"
    yield "bKash", "bKash", status
    for name, label in (("sslcommerz", "SSLCommerz"), ("aamarpay", "aamarPay")):
        values = settings.SUBSCRIPTION_SANDBOX_SECRETS.get(name, ("", "", ""))
        if len(values) != 3:
            yield label, label, "partial"
            continue
        store, password, relay = values
        yield label, label, presence(store, password)
        state = presence(relay)
        if state == "present" and len(relay) < 32:
            state = "partial"
        yield label + " · optional relay", label + " · ঐচ্ছিক রিলে", state
    yield "Nagad", "Nagad", "unsupported"


def configuration():
    mail = settings.EMAIL_BACKEND
    email = settings.ENGAGEMENT_EMAIL_ADAPTER
    sms = settings.ENGAGEMENT_SMS_ADAPTER
    if mail == "django.core.mail.backends.smtp.EmailBackend":
        signup_mail = smtp()
    elif mail in {"django.core.mail.backends." + backend + ".EmailBackend"
                  for backend in ("filebased", "locmem", "console", "dummy")}:
        signup_mail = "local"
    else:
        signup_mail = "unknown"
    messaging = [
        ("Account email", "অ্যাকাউন্টের ইমেইল", signup_mail),
        ("Signup SMS", "নিবন্ধনের এসএমএস",
         adapter(settings.SIGNUP_SMS_ADAPTER) if settings.SIGNUP_VERIFY_PHONE else "off"),
        ("Customer email", "ক্রেতাকে ইমেইল", campaign(email, smtp() if email == "smtp" else "partial")),
        ("Customer SMS", "ক্রেতাকে এসএমএস", campaign(sms, adapter(sms))),
        ("WooCommerce & courier", "WooCommerce ও কুরিয়ার",
         "mock" if settings.ENABLE_PROVIDER_SIMULATIONS else "off"),
    ]
    return (("Subscription payment sandbox", "সাবস্ক্রিপশন পেমেন্টের পরীক্ষা", list(sandbox())),
            ("Messages and integrations", "বার্তা ও অন্যান্য সংযোগ", messaging))
