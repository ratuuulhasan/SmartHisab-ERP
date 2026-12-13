from django.urls import path
from apps.signup import views as signup

from . import content, views

app_name = "public"
urlpatterns = [
    path("signup/", signup.start, name="signup"),
    path("signup/verify/", signup.verify, name="verify"),
    path("signup/complete/", signup.registered, name="registered"),
    path("website/images/<int:pk>/", views.image, name="image"),
    path("blog/<slug:post>/", views.page, name="post"),
    path("", views.page, name="home"),
    path("features/<slug:feature>/", views.page, name="feature"),
    path("solutions/<slug:industry>/", views.page, name="industry"),
    *(path(f"{key}/", views.page, {"key": key}, name=key) for key in content.PAGES),
]
