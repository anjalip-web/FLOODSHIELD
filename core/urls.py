from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('flood-risk/', views.flood_risk, name='flood_risk'),
    path('alerts/', views.alerts, name='alerts'),
    path('<str:module_name>/', views.module_placeholder, name='module_placeholder'),
]