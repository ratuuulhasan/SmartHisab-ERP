from django.urls import path
from . import views

base = "trade/<int:business>/<int:branch>/"
urlpatterns = [
    path(base, views.workspace, name="trade"),
    path(base + "stock/<int:pk>/", views.stock_card, name="trade-stock"),
    path(base + "contacts/new/", views.contact, name="trade-contact"),
    path(base + "contacts/<int:pk>/edit/", views.contact, name="trade-contact-edit"),
    path(base + "contacts/<int:pk>/ledger/", views.ledger, name="trade-ledger"),
    path(base + "documents/<int:pk>/", views.detail, name="trade-doc"),
    path(base + "post/<slug:operation>/", views.editor, name="trade-post"),
    path("api/v1/trade/<int:business>/<int:branch>/<slug:operation>/", views.action),
]
