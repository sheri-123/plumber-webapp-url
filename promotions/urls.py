from django.urls import path
from . import views

urlpatterns = [
    path('', views.promotions, name='promotions'),
    path('claim-offer/', views.claim_offer, name='claim_offer'),
    path('book-offer/', views.book_offer, name='book_offer'),
    path('seasonal-offers/<str:season>/', views.get_seasonal_offers, name='get_seasonal_offers'),
    path('referral-data/', views.get_referral_data, name='get_referral_data'),
    path('loyalty-data/', views.get_loyalty_data, name='get_loyalty_data'),
    path('create-social-post/', views.create_social_post, name='create_social_post'),
    path('analytics-data/', views.get_analytics_data, name='get_analytics_data'),
]