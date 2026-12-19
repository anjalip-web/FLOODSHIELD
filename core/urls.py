from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # User Registration
    path('register/', views.register, name='register'),

    # User Login
    path('login/', views.user_login, name='login'),

    # User Logout
    path('logout/', views.user_logout, name='logout'),
]