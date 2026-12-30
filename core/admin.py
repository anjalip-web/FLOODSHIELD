from django.contrib import admin
from .models import UserProfile, FloodPrediction

admin.site.register(UserProfile)
admin.site.register(FloodPrediction)