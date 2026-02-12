from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import ListingsAPIView, ListingDetailAPIView, RegisterAPIView, UserDetailAPIView, ContactInquiryAPIView
urlpatterns = [
    path("listings/", ListingsAPIView.as_view(), name="api-listings"),
    path("listings/<int:pk>/", ListingDetailAPIView.as_view(), name="api-listing-detail"),
    path("auth/register/", RegisterAPIView.as_view(), name="api-register"),
    path("auth/user/", UserDetailAPIView.as_view(), name="api-user-detail"),
    path("contacts/inquiry/", ContactInquiryAPIView.as_view(), name="api-contact-inquiry"),
    path("auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]
