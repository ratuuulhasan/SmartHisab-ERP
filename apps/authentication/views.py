import secrets
from datetime import timedelta

from django.contrib.auth import views as auth_views
from django.contrib.auth.forms import PasswordResetForm
from django.db import transaction
from django.http import HttpResponse
from django.utils import timezone
from django.utils.crypto import salted_hmac

from .models import AuthAttempt, User


def limited(request, identity, maximum=12):
    now = timezone.now()
    expiry = now + timedelta(minutes=10)
    keys = [("source", request.META.get("REMOTE_ADDR", ""), 100), ("identity", identity.strip().lower(), maximum)]
    with transaction.atomic():
        AuthAttempt.objects.filter(expires__lt=now).delete()
        blocked = False
        for kind, value, limit in keys:
            digest = salted_hmac("authentication." + kind, value, algorithm="sha256").hexdigest()
            row, _ = AuthAttempt.objects.select_for_update().get_or_create(key=digest, defaults={"expires": expiry})
            if row.count >= limit:
                blocked = True
            else:
                row.count += 1
                row.save(update_fields=["count"])
        return blocked


class Login(auth_views.LoginView):
    def form_valid(self, form):
        from django.shortcuts import redirect
        from .mfa import begin
        if begin(self.request, form.get_user(), self.get_success_url()):
            return redirect("mfa-verify")
        return super().form_valid(form)

    def post(self, request, *args, **kwargs):
        if limited(request, request.POST.get("username", "")):
            return HttpResponse("Too many attempts. Try again later.", status=429)
        return super().post(request, *args, **kwargs)


class Reset(auth_views.PasswordResetView):
    form_class = PasswordResetForm
    register = False

    def post(self, request, *args, **kwargs):
        if limited(request, request.POST.get("email", "")):
            return HttpResponse("Too many attempts. Try again later.", status=429)
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        if self.register:
            email = form.cleaned_data["email"].strip().lower()
            # Only the mailbox holder can set the first known password.
            if not User.objects.filter(email=email).exists():
                candidate = User(email=email)
                candidate.set_password(secrets.token_urlsafe(48))
                User.objects.get_or_create(email=email, defaults={"password": candidate.password})
        return super().form_valid(form)
