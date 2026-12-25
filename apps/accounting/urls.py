from django.urls import path
from . import views, thresholds

base = "books/<int:business>/<int:branch>/"
urlpatterns = [
    path(base+"monthly-expenses/", views.monthly_expenses, name="monthly-expenses"),
    path(base+"stock-alerts/", thresholds.settings, name="stock-alerts"),
    path(base+"reports/<slug:kind>/export/<slug:fmt>/",views.export_report,name="books-export"),
    path(base+"actions/<slug:op>/",views.action,name="book-action"),
    path(base+"reports/<slug:kind>/",views.books,name="books"),
    path("api/v1/"+base+"actions/<slug:op>/",views.api_action),
    path("api/v1/"+base+"reports/<slug:kind>/",views.api_report),
]
