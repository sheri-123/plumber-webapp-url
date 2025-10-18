from django.urls import path
from . import views

app_name = "bookings"

urlpatterns = [

    path('', views.bookings, name='bookings'),
    path('api/bookings/', views.get_bookings, name='get_bookings'),
    path('api/bookings/create/', views.create_booking, name='create_booking'),
    path('api/bookings/update-status/', views.update_booking_status, name='update_booking_status'),
]
