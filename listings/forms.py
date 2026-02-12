from django import forms

from .models import Listing, ListingReview


class ListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = [
            "title",
            "address",
            "city",
            "state",
            "zipcode",
            "map_url",
            "description",
            "price",
            "bedrooms",
            "bathrooms",
            "garage",
            "sqft",
            "lot_size",
            "photo_main",
            "photo_1",
            "photo_2",
            "photo_3",
            "photo_4",
            "photo_5",
            "photo_6",
            "is_published",
        ]


class ListingReviewForm(forms.ModelForm):
    class Meta:
        model = ListingReview
        fields = ["rating", "comment"]
