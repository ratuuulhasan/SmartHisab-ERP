"""Subscription sandbox protocols. Never use a callback as evidence of payment."""
from dataclasses import dataclass, field
from decimal import Decimal
from hashlib import md5, sha256
from hmac import compare_digest
from http.client import HTTPSConnection, HTTPException
import json
import re
from urllib.parse import urlencode, urlsplit

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.views.decorators.debug import sensitive_variables


class Retry(Exception):
    pass


class Mismatch(Exception):
    pass


def digest(value):
    return sha256(value.encode()).hexdigest()


@sensitive_variables()
def exchange(host, path, values, *, encoding=None, headers=None):
    # Fixed sandbox hosts, standard TLS verification, no redirects or proxy logging.
    conn = HTTPSConnection(host, timeout=8)
    try:
        if encoding:
            body = json.dumps(values) if encoding == "application/json" else urlencode(values)
            conn.request("POST", path, body.encode(), {"Content-Type": encoding, **(headers or {})})
        else:
            conn.request("GET", path + "?" + urlencode(values))
        response = conn.getresponse()
        if response.status != 200:
            raise Retry
        raw = response.read(65537)
        if len(raw) > 65536:
            raise Mismatch
        data = json.loads(raw, parse_float=Decimal)
        if not isinstance(data, dict):
            raise Mismatch
        return data
    except (OSError, HTTPException, ValueError, RecursionError):
        raise Retry from None
    finally:
        conn.close()


@dataclass(frozen=True)
class Adapter:
    store: str
    password: str = field(repr=False)
    relay: str = field(repr=False)

    def checkout(self, attempt):
        origin = settings.SUBSCRIPTION_SANDBOX_ORIGIN
        target = origin + "/api/v1/subscriptions/sandbox/return/"
        # Synthetic contact fields keep customer data out of the sandbox.
        values = dict(store_id=self.store, tran_id=attempt.reference, currency="BDT",
                      cus_name="Sandbox Tester", cus_email="sandbox@example.invalid",
                      cus_phone="01700000000", success_url=target, fail_url=target, cancel_url=target)
        link = self.start(values, str(attempt.invoice.total))
        if not isinstance(link, str) or len(link) > 2048 or not link.isascii() or "\\" in link:
            raise Mismatch
        parsed = urlsplit(link)
        if (parsed.scheme != "https" or parsed.netloc != self.host or parsed.path != self.page
                or not parsed.query or any(ord(c) < 33 for c in link)):
            raise Mismatch
        return link

    def verify(self, attempt):
        if digest(self.store) != attempt.merchant:
            raise Mismatch
        row, transaction, state = self.lookup(attempt.reference)
        if state in ("failed", "cancelled"):
            return state, ""
        if state != "matched":
            raise Retry
        amount = str(row.get("amount", ""))
        if (not re.fullmatch(r"[0-9]{1,12}(\.[0-9]{1,2})?", amount)
                or Decimal(amount) != attempt.invoice.total
                or row.get("currency") != attempt.invoice.currency or attempt.invoice.currency != "BDT"
                or not isinstance(transaction, str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,100}", transaction)):
            raise Mismatch
        return state, digest(transaction)


class SSLCommerz(Adapter):
    host = "sandbox.sslcommerz.com"
    page = "/gwprocess/v4/gw.php"

    def start(self, values, amount):
        values.update(store_passwd=self.password, total_amount=amount, product_name="Subscription",
                      product_category="Software", product_profile="general", shipping_method="NO",
                      cus_add1="Dhaka", cus_city="Dhaka", cus_country="Bangladesh",
                      ipn_url=settings.SUBSCRIPTION_SANDBOX_ORIGIN + "/api/v1/subscriptions/sandbox/sslcommerz/")
        data = exchange(self.host, "/gwprocess/v4/api.php", values, encoding="application/x-www-form-urlencoded")
        if data.get("status") != "SUCCESS":
            raise Mismatch
        return data.get("GatewayPageURL")

    def lookup(self, ref):
        data = exchange(self.host, "/validator/api/merchantTransIDvalidationAPI.php",
                        dict(store_id=self.store, store_passwd=self.password, tran_id=ref, format="json"))
        rows = data.get("element")
        if not rows:
            raise Retry
        if not isinstance(rows, list) or len(rows) != 1 or not isinstance(rows[0], dict):
            raise Mismatch
        row = rows[0]
        if row.get("tran_id") != ref or row.get("store_id", self.store) != self.store:
            raise Mismatch
        status = row.get("status")
        if status in ("VALID", "VALIDATED"):
            if str(row.get("risk_level")) != "0" or row.get("currency_type", "BDT") != "BDT":
                raise Mismatch
            return row, row.get("bank_tran_id"), "matched"
        return row, None, {"FAILED": "failed", "CANCELLED": "cancelled"}.get(str(status))

    def ipn(self, form):
        # Provider-mandated legacy checksum only wakes a server-side query.
        keys = form.get("verify_key", "").split(",")
        required = {"store_id", "tran_id", "status", "amount", "currency", "bank_tran_id"}
        if (not required.issubset(keys) or len(set(keys)) != len(keys) or form.get("store_id") != self.store
                or any(not re.fullmatch(r"[a-zA-Z0-9_]+", k) or k not in form or
                       k in ("store_passwd", "verify_sign", "verify_key") for k in keys)):
            raise PermissionDenied
        signed = {key: form[key] for key in keys}
        signed["store_passwd"] = md5(self.password.encode(), usedforsecurity=False).hexdigest()
        message = "&".join(f"{k}={signed[k]}" for k in sorted(signed))
        check = md5(message.encode(), usedforsecurity=False).hexdigest()
        if not compare_digest(check.encode(), form.get("verify_sign", "").encode()):
            raise PermissionDenied
        return form["tran_id"], check, digest(message)


class AamarPay(Adapter):
    host = "sandbox.aamarpay.com"
    page = "/paynow.php"

    def start(self, values, amount):
        values.update(signature_key=self.password, amount=amount, desc="Subscription", type="json")
        return exchange(self.host, "/jsonpost.php", values, encoding="application/json").get("payment_url")

    def lookup(self, ref):
        row = exchange(self.host, "/api/v1/trxcheck/request.php",
                       dict(store_id=self.store, signature_key=self.password, request_id=ref, type="json"))
        if row.get("mer_txnid") != ref or row.get("store_id") != self.store:
            raise Mismatch
        if str(row.get("status_code")) == "2":
            if row.get("pay_status") != "Successful" or str(row.get("risk_level")) not in ("None", "0"):
                raise Mismatch
            return row, row.get("pg_txnid"), "matched"
        return row, None, {"Failed": "failed", "Cancelled": "cancelled"}.get(str(row.get("pay_status")))


class FixtureOnly(Adapter):
    """Local normalized test double. No provider protocol or outbound requests."""
    def lookup(self, ref):
        row = settings.SUBSCRIPTION_TEST_RESULTS.get(ref)
        if not row:
            raise Retry
        if row["reference"] != ref or row["provider"] != self.store:
            raise Mismatch
        return row, row.get("transaction"), row.get("state")

    def checkout(self, attempt):
        return None


def available(business_id):
    if (not settings.ENABLE_PROVIDER_SIMULATIONS
            or str(business_id) != settings.SUBSCRIPTION_SANDBOX_BUSINESS
            or not re.fullmatch(r"[1-9][0-9]{0,17}", str(business_id))):
        return {}
    result = {}
    if re.fullmatch(r"https://[A-Za-z0-9.-]+", settings.SUBSCRIPTION_SANDBOX_ORIGIN):
        if not settings.DEBUG:
            from .bkash import Bkash
            keys = settings.BKASH_SANDBOX_SECRETS
            if len(keys) == 4 and all(isinstance(v, str) and re.fullmatch(r"[!-~]{1,512}", v) for v in keys):
                result["bkash"] = Bkash(*keys)
        for name, cls in (("sslcommerz", SSLCommerz), ("aamarpay", AamarPay)):
            store, password, relay = settings.SUBSCRIPTION_SANDBOX_SECRETS.get(name, ("", "", ""))
            if store and password:
                result[name] = cls(store, password, relay)
    if settings.DEBUG and hasattr(settings, "SUBSCRIPTION_TEST_RESULTS"):
        for name in ("bkash", "nagad"):
            result[name] = FixtureOnly(name, "", "")
    return result
