from django.urls import include, path
from . import api, sandbox_views, views
from apps.website import management_views as cms
from apps.signup.views import listings
from apps.signup import sales_views

operator_routes = [
    path("health/", views.system_health, name="health"),
    path("analytics/", views.revenue, name="analytics"),
    path("analytics/refund/", views.refund, name="refund"),
    path("support/", views.queue, name="support"),
    path("ticket/<int:target>/file/<int:reply>/", views.attachment, name="attachment"),
    path("sales/", sales_views.dashboard, name="sales"),
    path("sales/leads/<uuid:pk>/", sales_views.detail, name="lead"),
    path("sales/codes/<int:pk>/disable/", sales_views.disable, name="disable-code"),
    path("sandbox/", sandbox_views.queue, name="sandbox"),
    path("sandbox/retry/<int:target>/", sandbox_views.retry, name="sandbox-retry"),
    path("offers/", listings, name="offers"),
    path("offers/<int:pk>/", listings, name="offer"),
    path("website/", cms.dashboard, name="website"),
    path("website/preview/<int:pk>/", cms.preview_image, name="website-image"),
    path("website/<slug:language>/<slug:kind>/<slug:slug>/", cms.edit, name="website-edit"),
    path("", views.dashboard, name="dashboard"),
    path("configure/<slug:action>/", views.configure, name="configure"),
    path("business/<int:pk>/", views.business_detail, name="business"),
    path("business/<int:pk>/<slug:action>/", views.business_action, name="business-action"),
    path("verify/<int:pk>/", views.verify, name="verify"),
    path("proof/<int:pk>/", views.proof, name="proof"),
    path("ticket/<int:target>/", views.tickets, name="ticket"),
]

urlpatterns = [
    path("billing/<int:pk>/tickets/<int:target>/file/<int:reply>/", views.attachment, name="billing-attachment"),
    path("billing/<int:pk>/sandbox/<int:target>/<slug:provider>/", sandbox_views.checkout, name="sandbox-checkout"),
    path("api/v1/subscriptions/sandbox/bkash/return/", sandbox_views.bkash_return, name="bkash-return"),
    path("api/v1/subscriptions/sandbox/return/", sandbox_views.returned),
    path("api/v1/subscriptions/sandbox/<slug:provider>/", sandbox_views.webhook, name="sandbox-hook"),
    path("platform/", include((operator_routes, "platform"))),
    path("support/summary/<int:target>/", views.inspect, name="support-summary"),
    path("billing/<int:pk>/", views.account, name="billing"),
    path("billing/<int:pk>/documents/<int:target>/<slug:kind>/", views.document, name="billing-document"),
    path("billing/<int:pk>/export/", views.export, name="workspace-export"),
    path("billing/<int:pk>/revoke/<int:target>/", views.revoke, name="support-revoke"),
    path("billing/<int:pk>/tickets/<int:target>/", views.tickets, name="billing-ticket"),
    path("billing/<int:pk>/<slug:action>/", views.account_form, name="billing-action"),
    path("billing/<int:pk>/<slug:action>/<int:target>/", views.account_form, name="billing-target"),
    path("api/v1/subscriptions/current/", api.current),
    path("api/v1/subscriptions/renew/", api.renew),
]
