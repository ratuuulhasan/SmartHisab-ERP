from django.urls import path
from apps.signup import views as signup
from apps.signup import demo, sales_views

from . import content, views, seo

app_name = "public"
urlpatterns = [
    path("robots.txt", seo.robots, name="robots"),
    path("sitemap.xml", seo.sitemap, name="sitemap"),
    path("demo/session/", demo.change, name="demo-session"),
    path("demo/request/", sales_views.inquiry, {"source": "demo"}, name="demo-request"),
    path("contact/sales/", sales_views.inquiry, {"source": "contact"}, name="inquiry"),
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
