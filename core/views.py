import json
import os
import joblib
import pandas as pd
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import redirect, render

from .models import UserProfile, FloodPrediction

MODEL_PATH = os.path.join(settings.BASE_DIR, 'models', 'flood_risk_model.joblib')
FLOOD_MODEL = joblib.load(MODEL_PATH) if os.path.exists(MODEL_PATH) else None


def home(request):
    return render(request, 'core/home.html')


def register(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        role = request.POST.get('role', 'CITIZEN')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return redirect('register')

        user = User.objects.create_user(username=username, email=email, password=password)
        UserProfile.objects.create(user=user, role=role)
        messages.success(request, 'Account created successfully! Please log in.')
        return redirect('login')

    return render(request, 'core/register.html')


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Invalid username or password.')

    return render(request, 'core/login.html')


@login_required
def user_logout(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    return render(request, 'core/dashboard.html', {'profile': profile})


@login_required
def flood_risk(request):
    sample_zones = [
        {
            "name": "Kottayam Town",
            "lat": 9.5916,
            "lng": 76.5222,
            "risk": "MEDIUM",
            "rainfall": 145.0,
            "elevation": 12.0,
        },
        {
            "name": "Vaikom Lowland",
            "lat": 9.7470,
            "lng": 76.3951,
            "risk": "HIGH",
            "rainfall": 220.0,
            "elevation": 3.5,
        },
        {
            "name": "Pala Upstream",
            "lat": 9.7138,
            "lng": 76.6820,
            "risk": "LOW",
            "rainfall": 90.0,
            "elevation": 42.0,
        },
    ]

    prediction_result = None
    form_data = {}

    if request.method == 'POST':
        if FLOOD_MODEL is None:
            messages.error(request, 'Trained model file not found. Run train_model.py first.')
        else:
            try:
                rainfall = float(request.POST.get('rainfall_mm'))
                elevation = float(request.POST.get('elevation_m'))
                slope = float(request.POST.get('slope_deg'))
                river_distance = float(request.POST.get('river_distance_m'))
                location_name = request.POST.get('location_name', 'Custom Location').strip() or 'Custom Location'

                form_data = {
                    'location_name': location_name,
                    'rainfall_mm': rainfall,
                    'elevation_m': elevation,
                    'slope_deg': slope,
                    'river_distance_m': river_distance,
                }

                input_df = pd.DataFrame([{
                    'rainfall_mm': rainfall,
                    'elevation_m': elevation,
                    'slope_deg': slope,
                    'river_distance_m': river_distance,
                }])

                predicted_risk = FLOOD_MODEL.predict(input_df)[0]
                probabilities = FLOOD_MODEL.predict_proba(input_df)[0]
                prob_dict = {
                    cls: round(float(prob) * 100, 1)
                    for cls, prob in zip(FLOOD_MODEL.classes_, probabilities)
                }
                confidence = prob_dict.get(predicted_risk, 0.0)

                # Save prediction to SQLite
                FloodPrediction.objects.create(
                    user=request.user,
                    location_name=location_name,
                    rainfall_mm=rainfall,
                    elevation_m=elevation,
                    slope_deg=slope,
                    river_distance_m=river_distance,
                    risk_level=predicted_risk,
                    confidence=confidence,
                )

                prediction_result = {
                    'location_name': location_name,
                    'risk_level': predicted_risk,
                    'confidence': confidence,
                    'probabilities': prob_dict,
                }
            except (ValueError, TypeError):
                messages.error(request, 'Please enter valid numeric values for all environmental parameters.')

    recent_predictions = FloodPrediction.objects.filter(user=request.user).order_by('-created_at')[:10]

    return render(request, 'core/flood_risk.html', {
        'zones_json': json.dumps(sample_zones),
        'prediction_result': prediction_result,
        'form_data': form_data,
        'recent_predictions': recent_predictions,
    })


@login_required
def module_placeholder(request, module_name):
    return render(request, 'core/module_placeholder.html', {'module_name': module_name})