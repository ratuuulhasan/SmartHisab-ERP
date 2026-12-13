from django.urls import include, path
from . import api, views
from apps.website import management_views as cms
from apps.signup.views import listings

operator_routes = [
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
