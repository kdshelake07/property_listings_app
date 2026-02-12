from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings


@shared_task
def send_inquiry_email_task(listing_title: str, realtor_email: str):
    send_mail(
        "Property Listing Inquiry",
        f"There has been an inquiry for {listing_title}. Sign into admin for details.",
        settings.EMAIL_HOST_USER,
        [realtor_email, settings.EMAIL_HOST_USER],
        fail_silently=False,
    )
