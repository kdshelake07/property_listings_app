from django.contrib import admin
from .models import Listing, ListingReview
class ListingAdmin(admin.ModelAdmin):
    list_display =('id', 'title', 'is_published', 'price', 'list_date', 'realtor')
    list_display_links = ('id', 'title')
    list_filter = ('realtor',)
    list_editable = ('is_published',)
    search_fields = ('title', 'description', 'address', 'city', 'state', 'zipcode', 'price')
    list_per_page = 25
admin.site.register(Listing, ListingAdmin)


@admin.register(ListingReview)
class ListingReviewAdmin(admin.ModelAdmin):
    list_display = ("id", "listing", "user", "rating", "created_at")
    search_fields = ("listing__title", "user__username", "comment")
    list_filter = ("rating", "created_at")
