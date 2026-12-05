from django.urls import path
from . import views

base = "pos/<int:business>/<int:branch>/"
api = "api/v1/" + base
urlpatterns = [
    path(base,views.station,name="pos"),
    path(base+"invoice/<int:pk>/<slug:paper>/",views.receipt,name="pos-receipt"),
    path(api+"items/",views.lookup,name="pos-items"),
    path(api+"draft/<int:pk>/",views.draft,name="pos-draft"),
    path(api+"<slug:operation>/",views.command,name="pos-command"),
]
