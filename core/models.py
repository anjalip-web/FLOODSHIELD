from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('ADMIN', 'Admin'),
        ('CITIZEN', 'Citizen'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='CITIZEN')

    def __str__(self):
        return f"{self.user.username} ({self.role})"


class FloodPrediction(models.Model):
    RISK_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    location_name = models.CharField(max_length=100)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    rainfall_mm = models.FloatField()
    elevation_m = models.FloatField()
    slope_deg = models.FloatField()
    river_distance_m = models.FloatField()
    risk_level = models.CharField(max_length=10, choices=RISK_CHOICES)
    confidence = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.location_name} - {self.risk_level} ({self.confidence}%)"