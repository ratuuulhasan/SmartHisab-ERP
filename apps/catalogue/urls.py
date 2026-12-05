from django.urls import path
from . import api, views

urlpatterns = [
    path("api/v1/products/", api.collection),
    path("api/v1/products/barcode/", api.lookup),
    path("api/v1/products/<int:pk>/", api.resource),
    path("catalogue/<int:business_id>/", views.listing, name="catalogue"),
    path("catalogue/<int:business_id>/setup/", views.setup, name="catalogue-setup"),
    path("catalogue/<int:business_id>/product/<int:pk>/", views.detail, name="catalogue-detail"),
    path("catalogue/<int:business_id>/manage/<slug:action>/", views.editor, name="catalogue-new"),
    path("catalogue/<int:business_id>/manage/<slug:action>/<int:target>/", views.editor, name="catalogue-edit"),
    path("catalogue/<int:business_id>/image/<int:pk>/", views.image, name="catalogue-image"),
    path("catalogue/<int:business_id>/labels/", views.labels, name="catalogue-labels"),
    path("catalogue/<int:business_id>/import/", views.import_preview, name="catalogue-import"),
    path("catalogue/<int:business_id>/template/<slug:fmt>/", views.download, name="catalogue-template"),
]
