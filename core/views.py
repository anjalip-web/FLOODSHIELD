import json
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .models import UserProfile


def home(request):
    return render(request, 'core/home.html')


def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        role = request.POST.get('role', 'CITIZEN')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return redirect('register')

        user = User.objects.create_user(username=username, email=email, password=password)
        UserProfile.objects.create(user=user, role=role)
        login(request, user)
        return redirect('dashboard')

    return render(request, 'core/register.html')


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
            return redirect('login')

    return render(request, 'core/login.html')


def user_logout(request):
    logout(request)
    return redirect('home')


@login_required
def dashboard(request):
    return render(request, 'core/dashboard.html')


@login_required
def flood_risk(request):
    # Sample study-area points (Kottayam district, Kerala)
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
    return render(request, 'core/flood_risk.html', {
        'zones_json': json.dumps(sample_zones)
    })


@login_required
def module_placeholder(request, module_name):
    return render(request, 'core/module_placeholder.html', {'module_name': module_name})