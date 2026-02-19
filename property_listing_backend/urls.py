from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static
from listings.views import ListingSearchView
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('pages.urls')),
    path("search.html", ListingSearchView.as_view(), name="legacy_search"),
    path('listings/', include('listings.urls')),
    path('accounts/', include('accounts.urls')),
    path('contacts/', include('contacts.urls')),
    path('api/v1/', include('api.urls')),
    
    path("api/schema/", SpectacularAPIView.as_view(), name="api-schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="api-schema"), name="api-docs"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="api-schema"), name="api-redoc"),
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
