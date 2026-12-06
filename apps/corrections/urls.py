from django.urls import path
from . import views

base = "corrections/<int:business>/<int:branch>/"
urlpatterns = [path(base,views.index,name="corrections"),path(base+"new/<slug:kind>/",views.create,name="correction-new"),
    path(base+"<int:pk>/",views.detail,name="correction-detail"),
    path(base+"<int:pk>/<slug:name>/",views.transition,name="correction-step"),
    path("api/v1/"+base+"requests/",views.api),
    path("api/v1/"+base+"count-sheet/<int:pk>/",views.sheet),
    path("api/v1/"+base+"eligible/<int:pk>/",views.eligible,name="return-eligible"),
    path("api/v1/"+base+"requests/<int:pk>/<slug:name>/",views.api)]
