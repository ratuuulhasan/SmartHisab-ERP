from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import F
from django.http import Http404
from apps.trading.models import Document
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_GET, require_http_methods
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.catalogue.labels import label_image
from apps.corrections.returns import store_balance
from apps.subscriptions.policy import policy
from apps.trading.services import KeyConflict
from config.api_errors import error_response
from . import services
from .benefits import point_balance
from .forms import ACTIONS, form_for
from .models import Benefit, CommissionRule, Delivery, FollowUp, Lead, Listing, Profile, Promotion, Publication, RewardRule
from .notifications import unsubscribe


@login_required
@never_cache
@require_GET
def home(request,business,branch):
    ctx = services.scope(request.user,request.session,business,branch)
    actions = services.available(ctx)
    where = {"business":ctx.business,"branch":ctx.branch}
    data = {"ctx":ctx,"actions":actions,"tables":[]}
    def table(title,headings,rows):
        index = len(data["tables"])
        key = "page"+str(index)
        page = Paginator(rows,25).get_page(request.GET.get(key))
        data["tables"].append((title,headings,page,key))
    if "lead" in actions:
        table("Leads",["Name","Stage","Customer"],Lead.objects.filter(**where).order_by("-pk").values_list("name","stage","contact__name"))
        table("Follow-ups",["Lead","Due","Note","Completed"],FollowUp.objects.filter(**where).order_by("done","due","pk").values_list("lead__name","due","note","done"))
        data["profiles"] = Paginator(Profile.objects.filter(**where).select_related("contact","group").order_by("pk"),25).get_page(request.GET.get("profiles"))
    if "redeem" in actions:
        rows = Benefit.objects.filter(**where,document__in=ctx.documents(Document.objects.all()),profile__isnull=False).order_by("-pk").values_list(
            "document_id","profile__contact__name","kind","points","value")
        table("Customer reward ledger",["Document","Customer","Event","Points","BDT"],rows)
        if request.GET.get("wallet"):
            wallet_id = request.GET["wallet"]
            if not wallet_id.isascii() or not wallet_id.isdigit() or len(wallet_id)>18:
                raise Http404
            profile = get_object_or_404(Profile,**where,pk=int(wallet_id))
            data["wallet"] = (profile.contact.name,point_balance(profile),store_balance(profile.contact))
        data["wallets"] = Profile.objects.filter(**where).select_related("contact").order_by("contact__name")
    if "reward" in actions:
        data["rule"] = RewardRule.objects.filter(**where).first()
        table("Promotions",["Code","Group","Starts","Ends","Percent","Active"],Promotion.objects.filter(**where).order_by("-pk").values_list(
              "code","group__name","starts","ends","percent","active"))
    if "commission" in actions:
        table("Commission rules",["Employee","Percent"],CommissionRule.objects.filter(**where).order_by("pk").values_list("member__user__email","percent"))
        table("Commission ledger",["Document","Employee","Net basis","Commission"],Benefit.objects.filter(**where,document__in=ctx.documents(Document.objects.all()),member__isnull=False).order_by("-pk").values_list(
              "document_id","member__user__email","basis","value"))
    if "schedule" in actions:
        table("Notification history",["ID","Template","Due","Status","Attempts"],Delivery.objects.filter(**where).order_by("-pk").values_list(
              "pk","template__name","due","state","attempts"))
    if "publish" in actions:
        pub = Publication.objects.filter(**where,active=True).first()
        if pub:
            data["public_url"] = request.build_absolute_uri(reverse("crm-public",args=[pub.token]))
            data["qr"] = label_image(data["public_url"],"qr")
        table("Catalogue listings",["Public title","Category","Visible"],Listing.objects.filter(**where).order_by("pk").values_list("title","category","visible"))
    return render(request,"engagement/home.html",data)


@login_required
@never_cache
@sensitive_post_parameters("code","email","phone","evidence","note","body")
@require_http_methods(["GET","POST"])
def action(request,business,branch,op):
    ctx = services.scope(request.user,request.session,business,branch,op)
    form = form_for(ctx,op,request.POST if request.method=="POST" else None)
    if request.method=="GET" and op=="profile" and request.GET.get("profile","").isdecimal():
        row = get_object_or_404(Profile,business=ctx.business,branch=ctx.branch,pk=request.GET["profile"])
        form.initial.update(revision=row.revision,contact=row.contact_id,group=row.group_id,enrolled=row.enrolled,email=row.email,
                            phone=row.phone,email_consent=row.email_consent,sms_consent=row.sms_consent)
    if request.method=="POST":
        try:
            obj,token = services.command(request.user,request.session,business,branch,op,request.POST)
        except ValidationError as exc:
            form.add_error(None,exc.messages)
        else:
            if token:
                return render(request,"engagement/gift.html",{"ctx":ctx,"doc":obj,"code":token})
            return redirect("crm",business,branch)
    return render(request,"engagement/form.html",{"ctx":ctx,"form":form,"title":ACTIONS[op][2]})


@api_view(["POST"])
@never_cache
def api_action(request,business,branch,op):
    try:
        obj,token = services.command(request.user,request.session,business,branch,op,request.data)
    except ValidationError as exc:
        return error_response("conflict" if isinstance(exc,KeyConflict) else "invalid_input"," ".join(exc.messages),409 if isinstance(exc,KeyConflict) else 400)
    result = {"id":obj.pk}
    if token:
        result["gift_code"] = token
    return Response(result)


@never_cache
@require_GET
def public(request,token):
    pub = get_object_or_404(Publication.objects.select_related("business"),token=token,active=True,business__active=True,
                            branch__business_id=F("business_id"))
    terms = policy(pub.business)
    if not terms.permits("public_catalogue","write") or not terms.permits("catalogue","read"):
        raise Http404
    rows = Listing.objects.filter(
        business=pub.business, branch_id=pub.branch_id, visible=True,
        variant__business=pub.business, variant__product__business=pub.business,
        variant__product__active=True,
    )
    categories = rows.exclude(category="").order_by("category").values_list("category",flat=True).distinct()
    selected = request.GET.get("category","")
    if "\x00" in selected or len(selected) > Listing._meta.get_field("category").max_length:
        raise Http404
    if selected:
        rows = rows.filter(category=selected)
    fields = ["title","category"]+(["variant__retail"] if pub.prices else [])
    page = Paginator(rows.order_by("title","pk").values_list(*fields),24).get_page(request.GET.get("page"))
    return render(request,"engagement/public.html",{"title":pub.title,"categories":categories,"selected":selected,"page":page,"prices":pub.prices})


@never_cache
@require_http_methods(["GET","POST"])
def optout(request,token):
    if request.method=="POST":
        unsubscribe(token)
    return render(request,"engagement/optout.html",{"done":request.method=="POST"})
