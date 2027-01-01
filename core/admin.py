from django.contrib import admin
from .models import UserProfile, FloodPrediction, FloodAlert

admin.site.register(UserProfile)
admin.site.register(FloodPrediction)
admin.site.register(FloodAlert)