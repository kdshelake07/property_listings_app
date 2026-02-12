import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "property_listing_backend.settings")

app = Celery("property_listing_backend")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
