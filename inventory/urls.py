from django.urls import path
from . import views

app_name = "inventory"

urlpatterns = [
    path('', views.inventory, name='inventory'),
    path('add_inventory/', views.add_inventory, name='add_inventory'),
    path('update_inventory/', views.update_inventory, name='update_inventory'),
    path('delete_inventory/', views.delete_inventory, name='delete_inventory'),
    path('place_order/', views.place_order, name='place_order'),
    path('get_inventory/', views.get_inventory, name='get_inventory'),

]
