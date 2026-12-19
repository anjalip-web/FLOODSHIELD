from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm

from .forms import UserRegisterForm


# FloodShield Homepage
def home(request):
    return render(request, 'core/home.html')


# User Registration
def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')

    else:
        form = UserRegisterForm()

    return render(request, 'core/register.html', {'form': form})


# User Login
def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')

    else:
        form = AuthenticationForm()

    return render(request, 'core/login.html', {'form': form})


# User Logout
def user_logout(request):
    logout(request)
    return redirect('home')