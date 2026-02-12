from django.urls import path    
from . import views
urlpatterns = [
    path('', views.listings, name='listings'),
    path('search/', views.search, name='search'),
    path('listing/<int:listing_id>/', views.listing, name='listing'),
    path('create/', views.create_listing, name='create_listing'),
    path('listing/<int:listing_id>/edit/', views.edit_listing, name='edit_listing'),
    path('listing/<int:listing_id>/delete/', views.delete_listing, name='delete_listing'),
    path('listing/<int:listing_id>/review/', views.add_review, name='add_review'),
]
