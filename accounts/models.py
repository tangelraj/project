from django.conf import settings
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True)
    location = models.CharField(max_length=200, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    # additional v2 field
    preferences = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"Profile({self.user.username})"
