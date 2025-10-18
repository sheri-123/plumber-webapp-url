from django.urls import path
from . import views

app_name = "payments"

urlpatterns = [
    # ✅ Main payments page — jahan se saare transactions dikhte hain
    path('', views.payments, name='payments'),

    # ✅ Stripe PaymentIntent create karne aur transaction save karne ka route
    path("add/", views.add_payment, name="add_payment"),
    path("confirm/", views.confirm_payment, name="confirm_payment"),
    path("invoice/download/<str:invoice_id>/", views.download_invoice, name="download_invoice"),
]

