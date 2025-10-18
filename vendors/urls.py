from django.urls import path
from . import views

app_name = "vendors"

urlpatterns = [
    path('', views.vendors, name='vendors'),

    # API endpoint for placing orders
    path("api/place-order/", views.place_order, name="place_order"),

    # ✅ API endpoint for adding vendor
    path("api/add-vendor/", views.add_vendor, name="add_vendor"),
]
