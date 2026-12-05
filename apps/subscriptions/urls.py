from django.urls import path
from . import api, views

urlpatterns = [
    path("platform/", views.dashboard, name="platform"),
    path("platform/configure/<slug:action>/", views.configure, name="platform-configure"),
    path("platform/business/<int:pk>/", views.business_detail, name="platform-business"),
    path("platform/business/<int:pk>/<slug:action>/", views.business_action, name="platform-business-action"),
    path("platform/verify/<int:pk>/", views.verify, name="platform-verify"),
    path("platform/ticket/<int:target>/", views.tickets, name="platform-ticket"),
    path("support/summary/<int:target>/", views.inspect, name="support-summary"),
    path("billing/<int:pk>/", views.account, name="billing"),
    path("billing/<int:pk>/export/", views.export, name="workspace-export"),
    path("billing/<int:pk>/revoke/<int:target>/", views.revoke, name="support-revoke"),
    path("billing/<int:pk>/tickets/<int:target>/", views.tickets, name="billing-ticket"),
    path("billing/<int:pk>/<slug:action>/", views.account_form, name="billing-action"),
    path("billing/<int:pk>/<slug:action>/<int:target>/", views.account_form, name="billing-target"),
    path("api/v1/subscriptions/current/", api.current),
    path("api/v1/subscriptions/renew/", api.renew),
]
