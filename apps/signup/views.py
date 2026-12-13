from django.conf import settings
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods, require_safe

from apps.authentication.views import Reset, limited
from apps.subscriptions.models import Edition
from apps.subscriptions.views import platform
from apps.website.views import page_context
from . import offers, services
from .forms import Confirmation, OfferForm, Registration
from .models import Application, Offer
from .acquisition import initial


@platform
@require_http_methods(["GET", "POST"])
def listings(request, pk=None):
    if not pk:
        editions = Edition.objects.select_related("package", "offer").order_by("package__name", "-revision")
        return render(request, "signup/listings.html", {"editions": editions})
    edition = get_object_or_404(Edition.objects.select_related("package"), pk=pk)
    form = OfferForm(request.POST if request.method == "POST" else None,
                     instance=Offer.objects.filter(edition=edition).first())
    if request.method == "POST" and form.is_valid():
        try:
            offers.configure(request.user, edition.pk, form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
        else:
            return redirect("platform:offers")
    return render(request, "signup/listings.html", {"edition": edition, "form": form})


@never_cache
def register(request):
    if settings.REQUIRE_VERIFIED_TRIAL or Offer.objects.exists() or settings.SIGNUP_VERIFY_PHONE:
        return redirect("public:signup")
    return Reset.as_view(register=True, template_name="registration/register.html")(request)


def signup_page(request, step, **extra):
    context = page_context(request, "trial")
    context.update(step=step, **extra)
    return render(request, "signup/form.html", context)


@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
def start(request):
    if request.user.is_authenticated:
        return redirect("workspace:home")
    if request.method == "POST" and limited(request, "registration:" + request.POST.get("email", "")):
        return HttpResponse("Too many attempts. Try again later.", status=429)
    legal = offers.terms(request.LANGUAGE_CODE)
    if not legal or not services.available():
        return signup_page(request, "closed")
    form = Registration(request.POST if request.method == "POST" else None,
                        initial={**initial(request), "offer": request.GET.get("plan"), "terms_id": legal.pk})
    if not form.fields["offer"].queryset.exists():
        return signup_page(request, "closed")
    if request.method == "POST" and form.is_valid():
        if limited(request, "registration-phone:" + form.cleaned_data["phone"]):
            return HttpResponse("Too many attempts. Try again later.", status=429)
        try:
            pk = services.begin(dict(form.cleaned_data, lead_session=request.session.get("sales_inquiry")),
                                request.LANGUAGE_CODE)
        except ValidationError as exc:
            form.add_error(None, exc)
        except services.DeliveryError:
            form.add_error(None, "Verification could not be delivered. Please try again later.")
        else:
            request.session.cycle_key()
            request.session["signup"] = str(pk)
            return redirect("public:verify")
    return signup_page(request, "start", form=form)


@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
def verify(request):
    if request.user.is_authenticated:
        return redirect("workspace:home")
    pk = request.session.get("signup")
    if not pk:
        return redirect("public:signup")
    row = Application.objects.filter(pk=pk).first()
    if not row:
        return redirect("public:signup")
    if request.method == "POST" and limited(request, "confirm:" + pk):
        return HttpResponse("Too many attempts. Try again later.", status=429)
    form = Confirmation(request.POST if request.method == "POST" else None,
                        phone_required=bool(row.phone_digest))
    if request.method == "POST" and form.is_valid():
        try:
            success = services.complete(pk, form.cleaned_data)
        except services.Unavailable:
            form.add_error(None, "The account, plan or terms are no longer available. Sign in or restart registration.")
        except ValidationError as exc:
            form.add_error(None, exc)
        else:
            if success:
                request.session.pop("signup", None)
                request.session.pop("sales_inquiry", None)
                request.session["signup_done"] = True
                return redirect("public:registered")
            form.add_error(None, "Invalid or expired code. Restart registration after five incorrect attempts.")
    return signup_page(request, "verify", form=form)


@never_cache
@require_safe
def registered(request):
    if not request.session.pop("signup_done", False):
        return redirect("login")
    return signup_page(request, "done")
