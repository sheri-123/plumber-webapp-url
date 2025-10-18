# your_app_name/urls.py
from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),

    # Jobs
    path('api/jobs/', views.job_list_create_view, name='api_job_list_create'),
    path('api/jobs/<str:job_id>/', views.job_detail_view, name='api_job_detail'),

    # Clients
    path('api/clients/', views.client_list_create_view, name='api_client_list_create'),
    path('api/clients/<str:client_id>/', views.client_detail_view, name='api_client_detail'),

    # Invoices
    path('api/invoices/', views.invoices_list_create_view, name='api_invoices_list_create'),
    path('api/invoices/<str:invoice_id>/', views.invoice_detail_view, name='api_invoice_detail'),
]
