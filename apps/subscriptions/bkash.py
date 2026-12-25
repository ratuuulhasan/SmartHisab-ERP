"""bKash v2 without agreement. Sandbox only, never a billing settlement."""
from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
from hmac import compare_digest
import re
from urllib.parse import parse_qs, urlsplit

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.debug import sensitive_variables

from . import billing, gateways
from .gateways import Mismatch, Retry, digest
from .models import BkashCheckout, SandboxAttempt
from .policy import audit
from .reconciliation import eligible, verifiable

HOST = "tokenized.sandbox.bka.sh"
BASE = "/v2/tokenized-checkout/"
PAGE = "sandbox.payment.bkash.com"


def identifier(value):
    return isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9_.:-]{1,100}", value)


def check_amount(row, attempt):
    value = str(row.get("amount", ""))
    if (not re.fullmatch(r"[0-9]{1,12}(\.[0-9]{1,2})?", value)
            or Decimal(value) != attempt.invoice.total or row.get("currency") != "BDT"
            or attempt.invoice.currency != "BDT" or row.get("intent") != "sale"
            or any(k in row for k in ("errorCode", "externalCode", "internalCode"))
            or row.get("statusCode", "0000") != "0000"):
        raise Mismatch


def validate_result(row, attempt, payment_id, *, query):
    check_amount(row, attempt)
    key = "merchantInvoice" if query else "merchantInvoiceNumber"
    if (row.get("paymentId") != payment_id or row.get(key) != attempt.reference
            or row.get("payerReference") != attempt.reference):
        raise Mismatch
    if query and row.get("transactionStatus") == "Initiated" and not row.get("trxId"):
        return ""
    if row.get("transactionStatus") != "Completed" or not identifier(row.get("trxId")):
        raise Mismatch
    return digest(row["trxId"])


def check_redirect(url, payment_id):
    if not isinstance(url, str) or not re.fullmatch(r"[!-~]{1,2048}", url) or "\\" in url:
        raise Mismatch
    parsed = urlsplit(url)
    args = parse_qs(parsed.query, keep_blank_values=True, max_num_fields=20)
    if (parsed.scheme != "https" or parsed.netloc != PAGE or parsed.path != "/" or parsed.fragment
            or args.get("paymentId") != [payment_id] or not args.get("hash", [""])[0]
            or any(len(v) != 1 for v in args.values())):
        raise Mismatch


@dataclass(frozen=True, repr=False)
class Bkash:
    app_key: str
    app_secret: str
    username: str
    password: str
    relay = ""  # The generic SmartHisab relay cannot authorize bKash execution.

    @property
    def store(self):
        return "bkash-v2:" + digest(self.app_key + "\n" + self.username)

    @sensitive_variables()
    def grant(self):
        row = gateways.exchange(HOST, BASE + "auth/grant-token",
            {"app_key": self.app_key, "app_secret": self.app_secret}, encoding="application/json",
            headers={"username": self.username, "password": self.password})
        token = row.get("id_token")
        if (row.get("statusCode") != "0000" or row.get("token_type") != "Bearer"
                or not isinstance(token, str) or not re.fullmatch(r"[!-~]{1,8192}", token)):
            raise Mismatch
        return {"authorization": token, "x-app-key": self.app_key}

    @sensitive_variables()
    def checkout(self, attempt):
        callback = settings.SUBSCRIPTION_SANDBOX_ORIGIN + reverse("bkash-return")
        values = {"payerReference": attempt.reference, "merchantInvoiceNumber": attempt.reference,
                  "amount": str(attempt.invoice.total), "currency": "BDT", "intent": "sale",
                  "callbackURL": callback}
        row = gateways.exchange(HOST, BASE + "payment/create", values,
                                encoding="application/json", headers=self.grant())
        check_amount(row, attempt)
        payment_id, signature = row.get("paymentId"), row.get("signature")
        if (not identifier(payment_id) or not isinstance(signature, str)
                or not re.fullmatch(r"[!-~]{1,512}", signature)
                or row.get("merchantInvoiceNumber") != attempt.reference
                or row.get("transactionStatus") != "Initiated" or row.get("callbackURL") != callback):
            raise Mismatch
        url = row.get("bkashURL") or row.get("bKashURL")
        check_redirect(url, payment_id)
        try:
            with transaction.atomic():
                BkashCheckout.objects.create(attempt=attempt, payment_id=payment_id,
                                             signature_hash=digest(signature))
        except IntegrityError:
            raise Mismatch from None
        return url

    @sensitive_variables()
    def verify(self, attempt):
        if digest(self.store) != attempt.merchant:
            raise Mismatch
        item = BkashCheckout.objects.filter(attempt=attempt).first()
        if not item:
            raise Mismatch
        headers = self.grant()
        payload = {"paymentId": item.payment_id}
        if item.outcome == "success" and not item.execute_claimed:
            claim_execution(attempt, item)
            try:
                result = gateways.exchange(HOST, BASE + "payment/execute", payload,
                                           encoding="application/json", headers=headers)
            except Retry:
                # The network may have dropped after payment. Only query from here.
                pass
            else:
                item.execute_hash = validate_result(result, attempt, item.payment_id, query=False)
                item.save(update_fields=["execute_hash"])
        row = gateways.exchange(HOST, BASE + "query/payment", payload,
                                encoding="application/json", headers=headers)
        reference = validate_result(row, attempt, item.payment_id, query=True)
        if reference:
            if item.execute_hash and item.execute_hash != reference:
                raise Mismatch
            return "matched", reference
        if item.outcome in ("failure", "cancel") and not item.execute_claimed:
            return ("cancelled" if item.outcome == "cancel" else "failed"), ""
        raise Retry


@transaction.atomic
def claim_execution(attempt, item):
    # Same lock order as reconciliation. Commit the one-shot claim before any network call.
    billing.lock_business(attempt.invoice.business_id)
    current = SandboxAttempt.objects.select_for_update().get(pk=attempt.pk)
    now = timezone.now()
    if (current.state != "checking" or current.due != attempt.due or not current.due
            or current.due <= now or not eligible(current.invoice)
            or item.created <= now - timedelta(hours=24)):
        raise Mismatch
    if not BkashCheckout.objects.filter(pk=item.pk, attempt=current, outcome="success",
                                        execute_claimed=False).update(execute_claimed=True):
        raise Retry


@transaction.atomic
@sensitive_variables()
def receive(params):
    pk = settings.SUBSCRIPTION_SANDBOX_BUSINESS
    adapter = gateways.available(pk).get("bkash")
    if (not isinstance(adapter, Bkash) or set(params) != {"paymentID", "signature", "status"}
            or any(len(params.getlist(k)) != 1 for k in params) or not identifier(params["paymentID"])
            or params["status"] not in {"success", "failure", "cancel"}):
        raise PermissionDenied
    attempt = SandboxAttempt.objects.select_for_update(of=("self",)).filter(
        invoice__business_id=int(pk), provider="bkash", merchant=digest(adapter.store),
        bkashcheckout__payment_id=params["paymentID"]).first()
    if not attempt:
        raise PermissionDenied
    item = attempt.bkashcheckout
    if (not compare_digest(item.signature_hash, digest(params["signature"]))
            or item.created <= timezone.now() - timedelta(hours=24)):
        raise PermissionDenied
    if item.outcome:
        if item.outcome != params["status"]:
            raise PermissionDenied
        return
    if attempt.state not in {"waiting", "checking"} or not verifiable(attempt.invoice):
        raise PermissionDenied
    item.outcome = params["status"]
    item.save(update_fields=["outcome"])
    attempt.state, attempt.due = "waiting", timezone.now()
    attempt.save(update_fields=["state", "due", "updated"])
    audit(None, attempt.invoice.business, "sandbox.bkash.return", attempt.pk)
