from django.urls import path
from . import views

app_name = "categories"

urlpatterns = [
    path('', views.categories, name='categories'),
    path('api/process-payment/', views.process_payment, name='process_payment'),
    path('api/category/<str:category_name>/services/', views.get_category_services, name='category_services'),
    path('api/packages/', views.get_service_packages, name='service_packages'),
]