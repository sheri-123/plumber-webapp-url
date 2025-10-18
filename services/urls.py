from django.urls import path
from . import views

app_name = "services"

urlpatterns = [
    path('', views.services, name='services'),
    # API endpoints - make sure these are correct
    path('api/services/', views.services_api, name='services_api'),
    path('api/services/<uuid:service_id>/', views.service_detail_api, name='service_detail_api'),
    path('api/maintenance/', views.maintenance_api, name='maintenance_api'),
    path('api/reports/generate/', views.generate_report_api, name='generate_report_api'),
    path('api/export/csv/', views.export_services_csv, name='export_services_csv'),
]
