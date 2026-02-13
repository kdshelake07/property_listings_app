from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator
from datetime import datetime
from realtors.models import Realtor 


class Listing(models.Model):
    realtor = models.ForeignKey(Realtor, on_delete=models.DO_NOTHING)
    owner_profile = models.ForeignKey(
        "accounts.UserProfile",
        on_delete=models.SET_NULL,
        related_name="uploaded_listings",
        blank=True,
        null=True,
    )
    title = models.CharField(max_length=200)
    address = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    zipcode = models.CharField(max_length=20)
    map_url = models.URLField(blank=True)
    description = models.TextField(blank=True)
    price = models.IntegerField()
    bedrooms = models.IntegerField()
    bathrooms = models.DecimalField(max_digits=2, decimal_places=1)
    garage = models.IntegerField(default=0)
    sqft = models.IntegerField()
    lot_size = models.DecimalField(max_digits=5, decimal_places=1)
    photo_main = models.ImageField(upload_to='photos/%Y/%m/%d/')
    photo_1 = models.ImageField(upload_to='photos/%Y/%m/%d/', blank=True)
    photo_2 = models.ImageField(upload_to='photos/%Y/%m/%d/', blank=True)
    photo_3 = models.ImageField(upload_to='photos/%Y/%m/%d/', blank=True)
    photo_4 = models.ImageField(upload_to='photos/%Y/%m/%d/', blank=True)
    photo_5 = models.ImageField(upload_to='photos/%Y/%m/%d/', blank=True)
    photo_6 = models.ImageField(upload_to='photos/%Y/%m/%d/', blank=True)
    is_published = models.BooleanField(default=True)
    list_date = models.DateTimeField(default=datetime.now, blank=True)
    

    def __str__(self):
        return self.title
    
    
    class Meta:
        indexes = [
            models.Index(fields=["-list_date"]),
            models.Index(fields=["is_published", "-list_date"]),
            models.Index(fields=["city"]),
            models.Index(fields=["state"]),
            models.Index(fields=["price"]),
            models.Index(fields=["bedrooms"]),
        ]
        db_table = 'listings'


class ListingReview(models.Model):
    listing = models.ForeignKey(
        Listing, on_delete=models.CASCADE, related_name="reviews"
    )
    user = models.ForeignKey(
        "auth.User", on_delete=models.CASCADE, related_name="listing_reviews"
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(default=datetime.now)

    class Meta:
        unique_together = ("listing", "user")
        ordering = ["-created_at"]
        db_table = 'listing_reviews'

    def __str__(self):
        return f"{self.listing_id} - {self.user.username} ({self.rating})"
