from django.urls import path

from .views import (
    AddReviewView,
    CreateListingView,
    DeleteListingView,
    EditListingView,
    ListingDetailView,
    ListingsView,
    ListingSearchView,
)

urlpatterns = [
    path("", ListingsView.as_view(), name="listings"),
    path("search/", ListingSearchView.as_view(), name="search"),
    path("listing/<int:listing_id>/", ListingDetailView.as_view(), name="listing"),
    path("create/", CreateListingView.as_view(), name="create_listing"),
    path("listing/<int:listing_id>/edit/", EditListingView.as_view(), name="edit_listing"),
    path(
        "listing/<int:listing_id>/delete/",
        DeleteListingView.as_view(),
        name="delete_listing",
    ),
    path("listing/<int:listing_id>/review/", AddReviewView.as_view(), name="add_review"),
]
