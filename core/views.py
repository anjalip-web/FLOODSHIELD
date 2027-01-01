import json
import os
import joblib
import pandas as pd
import requests
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render

from .models import FloodAlert, FloodPrediction, UserProfile

MODEL_PATH = os.path.join(settings.BASE_DIR, 'models', 'flood_risk_model.joblib')
FLOOD_MODEL = joblib.load(MODEL_PATH) if os.path.exists(MODEL_PATH) else None

KOTTAYAM_LOCATIONS = {
    "kumarakom": {
        "name": "Kumarakom",
        "lat": 9.6175,
        "lng": 76.4301,
        "rainfall_mm": 260.0,
        "elevation_m": 4.0,
        "slope_deg": 1.5,
        "river_distance_m": 120.0,
    },
    "vaikom": {
        "name": "Vaikom",
        "lat": 9.7470,
        "lng": 76.3951,
        "rainfall_mm": 220.0,
        "elevation_m": 3.5,
        "slope_deg": 2.0,
        "river_distance_m": 180.0,
    },
    "kottayam town": {
        "name": "Kottayam Town",
        "lat": 9.5916,
        "lng": 76.5222,
        "rainfall_mm": 154.7,
        "elevation_m": 31.4,
        "slope_deg": 11.4,
        "river_distance_m": 2410.5,
    },
    "changanassery": {
        "name": "Changanassery",
        "lat": 9.4426,
        "lng": 76.5356,
        "rainfall_mm": 195.0,
        "elevation_m": 14.0,
        "slope_deg": 4.5,
        "river_distance_m": 650.0,
    },
    "pala hills": {
        "name": "Pala Hills",
        "lat": 9.7138,
        "lng": 76.6820,
        "rainfall_mm": 80.0,
        "elevation_m": 65.0,
        "slope_deg": 18.0,
        "river_distance_m": 3500.0,
    },
    "erattupetta": {
        "name": "Erattupetta",
        "lat": 9.6870,
        "lng": 76.7797,
        "rainfall_mm": 130.0,
        "elevation_m": 58.0,
        "slope_deg": 16.0,
        "river_distance_m": 900.0,
    },
}


def fetch_live_weather_and_elevation(lat, lng):
    """Fetch real-time elevation and daily rainfall from Open-Meteo (free, no key)."""
    data = {}
    try:
        elev_resp = requests.get(
            "https://api.open-meteo.com/v1/elevation",
            params={"latitude": lat, "longitude": lng},
            timeout=3,
        )
        if elev_resp.status_code == 200:
            elev_json = elev_resp.json()
            if "elevation" in elev_json and elev_json["elevation"]:
                data["elevation_m"] = round(float(elev_json["elevation"][0]), 1)
    except Exception:
        pass

    try:
        weather_resp = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={"latitude": lat, "longitude": lng, "daily": "precipitation_sum", "timezone": "Asia/Kolkata"},
            timeout=3,
        )
        if weather_resp.status_code == 200:
            w_json = weather_resp.json()
            precip = w_json.get("daily", {}).get("precipitation_sum", [])
            if precip and precip[0] is not None:
                data["rainfall_mm"] = round(float(precip[0]), 1)
    except Exception:
        pass

    return data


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
    active_alerts = FloodAlert.objects.filter(is_active=True).order_by('-created_at')[:3]
    return render(request, 'core/dashboard.html', {
        'profile': profile,
        'active_alerts': active_alerts,
    })


@login_required
def flood_risk(request):
    sample_zones = [
        {"name": "Kottayam Town", "lat": 9.5916, "lng": 76.5222, "risk": "MEDIUM", "rainfall": 145.0, "elevation": 12.0},
        {"name": "Vaikom Lowland", "lat": 9.7470, "lng": 76.3951, "risk": "HIGH", "rainfall": 220.0, "elevation": 3.5},
        {"name": "Pala Upstream", "lat": 9.7138, "lng": 76.6820, "risk": "LOW", "rainfall": 90.0, "elevation": 42.0},
    ]

    prediction_result = None
    form_data = {}
    data_source = "Preset / Manual"

    if request.method == 'POST':
        if FLOOD_MODEL is None:
            messages.error(request, 'Trained model file not found. Run train_model.py first.')
        else:
            try:
                location_name = request.POST.get('location_name', '').strip()
                preset = KOTTAYAM_LOCATIONS.get(location_name.lower())

                lat_raw = request.POST.get('latitude', '').strip()
                lng_raw = request.POST.get('longitude', '').strip()
                latitude = float(lat_raw) if lat_raw else (preset['lat'] if preset else None)
                longitude = float(lng_raw) if lng_raw else (preset['lng'] if preset else None)

                live_data = {}
                if latitude is not None and longitude is not None and request.POST.get('use_live') == 'on':
                    live_data = fetch_live_weather_and_elevation(latitude, longitude)
                    if live_data:
                        data_source = "Open-Meteo Live API"

                def get_val(field_name, preset_key):
                    if field_name in live_data:
                        return live_data[field_name]
                    raw = request.POST.get(field_name, '').strip()
                    if raw != '':
                        return float(raw)
                    if preset:
                        return preset[preset_key]
                    raise ValueError(f"Missing {field_name}")

                rainfall = get_val('rainfall_mm', 'rainfall_mm')
                elevation = get_val('elevation_m', 'elevation_m')
                slope = get_val('slope_deg', 'slope_deg')
                river_distance = get_val('river_distance_m', 'river_distance_m')

                display_name = preset['name'] if preset else (location_name or 'Custom Location')

                form_data = {
                    'location_name': display_name,
                    'latitude': latitude if latitude is not None else '',
                    'longitude': longitude if longitude is not None else '',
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

                FloodPrediction.objects.create(
                    user=request.user,
                    location_name=display_name,
                    latitude=latitude,
                    longitude=longitude,
                    rainfall_mm=rainfall,
                    elevation_m=elevation,
                    slope_deg=slope,
                    river_distance_m=river_distance,
                    risk_level=predicted_risk,
                    confidence=confidence,
                )

                prediction_result = {
                    'location_name': display_name,
                    'risk_level': predicted_risk,
                    'confidence': confidence,
                    'probabilities': prob_dict,
                    'data_source': data_source,
                }
            except (ValueError, TypeError):
                messages.error(request, 'Location not found in presets. Please select a known Kottayam location.')

    recent_predictions = FloodPrediction.objects.filter(user=request.user).order_by('-created_at')[:10]

    saved_markers = [
        {
            "name": p.location_name,
            "lat": p.latitude,
            "lng": p.longitude,
            "risk": p.risk_level,
            "confidence": p.confidence,
            "rainfall": p.rainfall_mm,
            "elevation": p.elevation_m,
            "created_at": p.created_at.strftime("%d %b %Y, %H:%M"),
        }
        for p in recent_predictions
        if p.latitude is not None and p.longitude is not None
    ]

    return render(request, 'core/flood_risk.html', {
        'zones_json': json.dumps(sample_zones),
        'saved_markers_json': json.dumps(saved_markers),
        'locations_json': json.dumps(KOTTAYAM_LOCATIONS),
        'locations_list': [v['name'] for v in KOTTAYAM_LOCATIONS.values()],
        'prediction_result': prediction_result,
        'form_data': form_data,
        'recent_predictions': recent_predictions,
    })


@login_required
def alerts(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    is_admin = (profile.role == 'ADMIN') or request.user.is_superuser

    if request.method == 'POST' and is_admin:
        action = request.POST.get('action', 'create')
        if action == 'resolve':
            alert_id = request.POST.get('alert_id')
            alert_obj = get_object_or_404(FloodAlert, id=alert_id)
            alert_obj.is_active = False
            alert_obj.save()
            messages.success(request, f'Alert for {alert_obj.location} marked as resolved.')
        else:
            location = request.POST.get('location', '').strip()
            severity = request.POST.get('severity', 'ADVISORY')
            message_text = request.POST.get('message', '').strip()
            if location and message_text:
                FloodAlert.objects.create(
                    location=location,
                    severity=severity,
                    message=message_text,
                    created_by=request.user,
                )
                messages.success(request, f'{severity} alert issued for {location}.')
        return redirect('alerts')

    active_alerts = FloodAlert.objects.filter(is_active=True).order_by('-created_at')
    resolved_alerts = FloodAlert.objects.filter(is_active=False).order_by('-created_at')[:5]

    return render(request, 'core/alerts.html', {
        'is_admin': is_admin,
        'active_alerts': active_alerts,
        'resolved_alerts': resolved_alerts,
    })


@login_required
def module_placeholder(request, module_name):
    return render(request, 'core/module_placeholder.html', {'module_name': module_name})