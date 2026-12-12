from django.urls import path
from . import views

base = "engagement/<int:business>/<int:branch>/"
urlpatterns = [path(base,views.home,name="crm"),path(base+"<slug:op>/",views.action,name="crm-action"),
               path("api/v1/"+base+"<slug:op>/",views.api_action),path("shop/<uuid:token>/",views.public,name="crm-public"),
               path("unsubscribe/<str:token>/",views.optout,name="crm-unsubscribe")]
