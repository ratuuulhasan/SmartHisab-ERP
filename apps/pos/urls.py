from django.urls import path
from . import views
from . import cards, variances, wallets

base = "pos/<int:business>/<int:branch>/"
api = "api/v1/" + base
urlpatterns = [
    path(base+"variances/", variances.queue, name="pos-variances"),
    path(base+"variances/<int:pk>/", variances.review, name="pos-review"),
    path(base,views.station,name="pos"),
    path(base+"cards/", cards.queue, name="pos-cards"),
    path(base+"wallets/", wallets.review, name="pos-wallets"),
    path(base+"invoice/<int:pk>/<slug:paper>/",views.receipt,name="pos-receipt"),
    path(api+"items/",views.lookup,name="pos-items"),
    path(api+"draft/<int:pk>/",views.draft,name="pos-draft"),
    path(api+"<slug:operation>/",views.command,name="pos-command"),
]
