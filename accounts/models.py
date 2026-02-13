from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    ROLE_USER = "user"
    ROLE_AGENT = "agent"
    ROLE_DEVELOPER = "developer"
    ROLE_CHOICES = (
        (ROLE_USER, "Normal User"),
        (ROLE_AGENT, "Register as Agent"),
        (ROLE_DEVELOPER, "Register as Developer"),
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_USER)
    photo = models.ImageField(upload_to="profile_photos/", blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True)
    bio = models.TextField(blank=True)
    class Meta:
        db_table = 'user_profiles'

    def __str__(self):
        return f"{self.user.username} ({self.role})"
