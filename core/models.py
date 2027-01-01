from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('CITIZEN', 'Citizen'),
        ('ADMIN', 'Admin'),
        ('RESPONDER', 'Responder'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='CITIZEN')

    def __str__(self):
        return f"{self.user.username} ({self.role})"


class FloodPrediction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    location_name = models.CharField(max_length=100)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    rainfall_mm = models.FloatField()
    elevation_m = models.FloatField()
    slope_deg = models.FloatField()
    river_distance_m = models.FloatField()
    risk_level = models.CharField(max_length=20)
    confidence = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.location_name} — {self.risk_level} ({self.confidence}%)"


class FloodAlert(models.Model):
    SEVERITY_CHOICES = [
        ('ADVISORY', 'Advisory (Yellow)'),
        ('WATCH', 'Watch (Orange)'),
        ('WARNING', 'Warning (Red)'),
    ]
    location = models.CharField(max_length=100)
    severity = models.CharField(max_length=15, choices=SEVERITY_CHOICES, default='ADVISORY')
    message = models.TextField()
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.severity}] {self.location}"