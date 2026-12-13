"""Short-lived synthetic stores. No tenant, payment or messaging services."""
from datetime import timedelta
from decimal import Decimal
import secrets

from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import redirect
from django.utils import timezone
from django.utils.crypto import salted_hmac
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from apps.authentication.views import limited
from apps.subscriptions.models import PlatformSettings
from .models import DemoBusiness, DemoSale


STOCK = {
    "shoe-store": [("Trainer · 40", "স্নিকার · ৪০", 1800), ("Sandal · 39", "স্যান্ডেল · ৩৯", 950)],
    "clothing-store": [("Blue shirt · M", "নীল শার্ট · এম", 850), ("Denim · 32", "জিন্স · ৩২", 1200)],
    "super-shop": [("Rice · 1 kg", "চাল · ১ কেজি", 75), ("Milk · 1 L", "দুধ · ১ লিটার", 95)],
    "cosmetics-store": [("Rose tint", "গোলাপি টিন্ট", 450), ("Face wash", "ফেস ওয়াশ", 250)],
    "electronics-store": [("USB cable", "ইউএসবি কেবল", 290), ("Headset", "হেডসেট", 1450)],
    "wholesale": [("Tea · carton", "চা · কার্টন", 2900), ("Soap · case", "সাবান · বাক্স", 3500)],
}


def fingerprint(token):
    return salted_hmac("demo.session", token, algorithm="sha256").hexdigest()


def current(request, lock=False):
    token = request.session.get("demo_token")
    if not token or request.user.is_authenticated:
        return None
    stores = DemoBusiness.objects.select_for_update() if lock else DemoBusiness.objects.all()
    return stores.filter(token_hash=fingerprint(token), expires__gt=timezone.now()).first()


def summary(request):
    store = current(request)
    if not store:
        return {}
    items = [{"name": row[int(request.LANGUAGE_CODE == "bn")], "price": row[2], "left": 10}
             for row in STOCK[store.sector]]
    total = Decimal("0.00")
    for sale in store.demosale_set.all():
        items[sale.item]["left"] -= sale.quantity
        total += sale.amount
    return {"store": store, "products": items, "total": total}


@never_cache
@require_POST
def change(request):
    if request.user.is_authenticated or PlatformSettings.objects.filter(pk=1, maintenance=True).exists():
        raise PermissionDenied
    identity = "demo:" + request.META.get("REMOTE_ADDR", "")
    if limited(request, identity):
        return HttpResponse(status=429)
    action = request.POST.get("action")
    with transaction.atomic():
        store = current(request, lock=True)
        if action == "start":
            sector = request.POST.get("sector")
            if store or sector not in STOCK:
                return HttpResponse(status=400)
        else:
            if not store:
                return HttpResponse(status=410)
            if (request.POST.get("store") != str(store.pk)
                    or request.POST.get("version") != str(store.version)):
                return HttpResponse(status=409)
            sector = store.sector
        if action in ("start", "reset", "end"):
            if store:
                store.delete()
            request.session.pop("demo_token", None)
            if action != "end":
                token = secrets.token_urlsafe(32)
                DemoBusiness.objects.create(token_hash=fingerprint(token), sector=sector,
                    expires=store.expires if store else timezone.now() + timedelta(minutes=15))
                request.session["demo_token"] = token
        elif action == "sell":
            raw = request.POST.get("item")
            qty = request.POST.get("quantity")
            if raw not in ("0", "1") or qty not in {str(i) for i in range(1, 11)}:
                return HttpResponse(status=400)
            item, quantity = int(raw), int(qty)
            used = sum(store.demosale_set.filter(item=item).values_list("quantity", flat=True))
            if used + quantity > 10:
                return HttpResponse(status=400)
            DemoSale.objects.create(store=store, item=item, quantity=quantity,
                                    amount=Decimal(STOCK[sector][item][2]) * quantity)
            store.version += 1
            store.save(update_fields=["version"])
        else:
            return HttpResponse(status=400)
    return redirect("public:demo")
