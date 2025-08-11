
from django.db import models

class Role(models.Model):
    name = models.CharField(max_length=50)

class UserProfile(models.Model):
    user_id = models.IntegerField()  # Linked to auth user externally
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    last_login_module = models.CharField(max_length=100, blank=True, null=True)
