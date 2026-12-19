from django.contrib.auth import authenticate, login, logout
from django.views.decorators.csrf import csrf_protect
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from apps.authentication.views import limited
from .context import memberships, resolve, switch_branch, switch_business
from .models import Business
from config.api_errors import error_response


class LoginInput(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(trim_whitespace=False, write_only=True)


class BusinessInput(serializers.Serializer):
    business_id = serializers.IntegerField(min_value=1)


class BranchInput(BusinessInput):
    branch_id = serializers.IntegerField(min_value=1)


def validated(schema, request):
    form = schema(data=request.data)
    form.is_valid(raise_exception=True)
    return form.validated_data


@api_view(["POST"])
@permission_classes([AllowAny])
@csrf_protect
def sign_in(request):
    values = validated(LoginInput, request)
    if limited(request, values["email"]):
        return error_response("rate_limited", "Too many attempts.", 429)
    user = authenticate(request, username=values["email"], password=values["password"])
    if user is None:
        return error_response("invalid_credentials", "Invalid credentials.", 403)
    from apps.authentication.mfa import begin
    if begin(request, user, "/app/"):
        return Response({"code": "mfa_required", "url": "/accounts/mfa/verify/"}, status=202)
    login(request, user)
    return Response({"id": user.pk})


@api_view(["POST"])
def sign_out(request):
    logout(request)
    return Response(status=204)


@api_view(["GET"])
def me(request):
    ctx = resolve(request.user, request.session) if request.session.get("business") else None
    return Response({"id": request.user.pk, "email": request.user.email,
                     "business_id": ctx.business.pk if ctx else None,
                     "branch_id": ctx.branch.pk if ctx and ctx.branch else None})


def listing(request, rows):
    pager = PageNumberPagination()
    pager.page_size = 50
    return pager.get_paginated_response(pager.paginate_queryset(rows, request))


@api_view(["GET"])
def businesses(request):
    rows = Business.objects.filter(pk__in=memberships(request.user).values("business_id"))
    return listing(request, rows.order_by("id").values("id", "name"))


@api_view(["POST"])
def business_switch(request):
    switch_business(request, validated(BusinessInput, request)["business_id"])
    return Response(status=204)


@api_view(["GET"])
def branches(request):
    from apps.subscriptions.policy import require_access
    ctx = resolve(request.user, request.session)
    require_access(ctx.business, "branch")
    return listing(request, ctx.branches().values("id", "name"))


@api_view(["POST"])
def branch_switch(request):
    values = validated(BranchInput, request)
    if values["business_id"] != request.session.get("business"):
        return error_response("context_changed", "Workspace changed.", 409)
    switch_branch(request, values["branch_id"])
    return Response(status=204)


@api_view(["GET"])
def warehouses(request):
    return listing(request, resolve(request.user, request.session).warehouses().values("id", "name", "branch_id"))
