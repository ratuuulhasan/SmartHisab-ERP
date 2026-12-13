from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods, require_POST

from apps.authentication.views import limited
from apps.subscriptions.views import platform
from apps.website.views import page_context
from . import acquisition, forms, services
from .models import Referral, SalesLead


@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
def inquiry(request, source):
    if request.method == "POST" and limited(request, "sales:" + request.META.get("REMOTE_ADDR", "")):
        return HttpResponse(status=429)
    kind = "demo" if source == "demo" else "quote" if request.GET.get("quote") else "contact"
    form = forms.Inquiry(request.POST if request.method == "POST" else None,
                         initial={**acquisition.initial(request), "kind": kind})
    if form.is_valid():
        if not services.available():
            return HttpResponse(status=503)
        try:
            lead = acquisition.capture(form.cleaned_data, source)
        except ValidationError as exc:
            form.add_error(None, exc)
        else:
            request.session.pop("sales_inquiry", None)
            if lead.tracking_consent:
                request.session["sales_inquiry"] = str(lead.pk)
            request.session["inquiry_sent"] = True
            return redirect("public:inquiry")
    sent = request.method == "GET" and request.session.pop("inquiry_sent", False)
    context = page_context(request, "trial" if sent else "contact")
    context.update(form=form, sent=sent)
    return render(request, "signup/inquiry.html", context)


@platform
@never_cache
@require_http_methods(["GET", "POST"])
def dashboard(request):
    form = forms.CodeForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        try:
            acquisition.change_code(request.user, form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
        else:
            return redirect("platform:sales")
    status = request.GET.get("status", "")
    leads = SalesLead.objects.select_related("referral").order_by("-consent_at", "-pk")
    if status in dict(SalesLead.STATES):
        leads = leads.filter(status=status)
    else:
        status = ""
    totals, groups = acquisition.metrics(request.user)
    return render(request, "signup/sales.html", dict(form=form, totals=totals,
        groups=Paginator(groups, 20).get_page(request.GET.get("group")),
        codes=Paginator(Referral.objects.order_by("-pk"), 20).get_page(request.GET.get("codes")),
        states=SalesLead.STATES, status=status, leads=Paginator(leads, 25).get_page(request.GET.get("page"))))


@platform
@require_POST
def disable(request, pk):
    acquisition.change_code(request.user, pk=pk)
    return redirect("platform:sales")


@platform
@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
def detail(request, pk):
    lead = get_object_or_404(SalesLead, pk=pk)
    form = forms.FollowForm(request.POST if request.method == "POST" else None,
                            initial={"status": lead.status, "version": lead.version})
    if form.is_valid():
        try:
            acquisition.follow(request.user, pk, form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
        else:
            return redirect("platform:lead", pk=pk)
    trial = acquisition.cohort(request.user).filter(lead=lead).first()
    return render(request, "signup/lead.html", dict(lead=lead, form=form, trial=trial,
        notes=lead.salesnote_set.select_related("author").order_by("-pk")))
