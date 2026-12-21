from django.contrib.auth import views as auth
from django.urls import include, path

from apps.authentication import factor_views
from apps.authentication.views import Login, Reset
from apps.signup.views import register
from apps.onboarding.views import wizard
from apps.industry import views as industry, operations_views
from apps.integrations.views import mapping_detail, workspace as integrations
from apps.integrations.webhooks import receive
from apps.tenants import api, views

urlpatterns = [
    path("api/v1/industry/<int:business>/<int:branch>/<str:op>/", industry.api_action),
    path("industry/<int:business>/<int:branch>/", industry.workspace, name="industry"),
    path("industry/<int:business>/<int:branch>/kot/<int:pk>/", industry.kitchen, name="industry-kot"),
    path("industry/<int:business>/<int:branch>/<str:op>/", industry.workspace, name="industry-action"),
    path("operations/<int:business>/<int:branch>/<slug:op>/", operations_views.workspace, name="operations"),
    path("integrations/<int:business>/<int:branch>/mapping/<int:pk>/", mapping_detail, name="integration-mapping"),
    path("integrations/<int:business>/<int:branch>/", integrations, name="integrations"),
    path("api/v1/webhooks/<str:provider>/<uuid:ident>/", receive, name="integration-webhook"),
    path("", include("apps.engagement.urls")),
    path("language/", include("django.conf.urls.i18n")),
    path("", include("apps.catalogue.urls")),
    path("", include("apps.trading.urls")),
    path("", include("apps.pos.urls")),
    path("", include("apps.corrections.urls")),
    path("", include("apps.accounting.urls")),
    path("", include("apps.subscriptions.urls")),
    path("", include("apps.website.urls")),
    path("app/", include(([
        path("", views.home, name="home"),
        path("setup/<int:business>/", wizard, name="setup"),
    ], "workspace"))),
    path("accounts/mfa/", factor_views.security, name="security"),
    path("accounts/mfa/verify/", factor_views.verify, name="mfa-verify"),
    path("api/v1/auth/mfa/", factor_views.verify_api),
    path("accounts/login/", Login.as_view(), name="login"),
    path("accounts/logout/", auth.LogoutView.as_view(), name="logout"),
    path("accounts/register/", register, name="register"),
    path("accounts/member/", Reset.as_view(register=True, template_name="registration/register.html"), name="member-register"),
    path("accounts/reset/", Reset.as_view(), name="password_reset"),
    path("accounts/reset/sent/", auth.PasswordResetDoneView.as_view(), name="password_reset_done"),
    path("accounts/reset/<uidb64>/<token>/", auth.PasswordResetConfirmView.as_view(), name="password_reset_confirm"),
    path("accounts/reset/complete/", auth.PasswordResetCompleteView.as_view(), name="password_reset_complete"),
    path("business/new/", views.business_create, name="business-create"),
    path("switch/<str:kind>/", views.switch, name="switch"),
    path("manage/<str:action>/", views.manage, name="manage"),
    path("manage/<str:action>/<int:target>/", views.manage, name="edit"),
    path("api/v1/auth/login/", api.sign_in),
    path("api/v1/auth/logout/", api.sign_out),
    path("api/v1/auth/me/", api.me),
    path("api/v1/businesses/", api.businesses),
    path("api/v1/businesses/switch/", api.business_switch),
    path("api/v1/branches/", api.branches),
    path("api/v1/branches/switch/", api.branch_switch),
    path("api/v1/warehouses/", api.warehouses),
]
