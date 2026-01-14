from django.urls import path    
from . import views
urlpatterns = [
    path('', views.listings, name='listings'),
    path('search/', views.search, name='search'),
    path('listing/<int:listing_id>/', views.listing, name='listing'),
]