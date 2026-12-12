from django.urls import path

from . import content, views

app_name = "public"
urlpatterns = [
    path("", views.page, name="home"),
    path("features/<slug:feature>/", views.page, name="feature"),
    path("solutions/<slug:industry>/", views.page, name="industry"),
    *(path(f"{key}/", views.page, {"key": key}, name=key) for key in content.PAGES),
]
