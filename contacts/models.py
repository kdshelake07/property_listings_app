from datetime import datetime
from django.db import models

# Create your models here.
class Contact(models.Model):
    listing = models.CharField(max_length=200)
    listing_id = models.IntegerField()
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    message = models.TextField(blank=True)
    contact_date = models.DateTimeField(default=datetime.now, blank=True)
    user_id = models.IntegerField(blank=True, null=True)
    recipient_user_id = models.IntegerField(blank=True, null=True)
    class Meta:
        db_table = 'property_inquiries'

    def __str__(self):
        return self.name
