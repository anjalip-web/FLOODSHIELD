from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('flood-risk/', views.flood_risk, name='flood_risk'),
    path('alerts/', views.alerts, name='emergency_alerts'),

    # Placeholder routes for upcoming modules
    path('evacuation-rescue/', views.module_placeholder, {'module_name': 'Evacuation & Rescue'}, name='evacuation_rescue'),
    path('relief-camps/', views.module_placeholder, {'module_name': 'Relief Camps'}, name='relief_camps'),
    path('supply-tracking/', views.module_placeholder, {'module_name': 'Relief & Supply Tracking'}, name='supply_tracking'),
    path('relief-tracking/', views.module_placeholder, {'module_name': 'Relief Tracking'}, name='relief_tracking'),
    path('road-reports/', views.module_placeholder, {'module_name': 'Road & Flood Reports'}, name='road_reports'),
    path('water-safety/', views.module_placeholder, {'module_name': 'Water Safety'}, name='water_safety'),
    path('damage-assessment/', views.module_placeholder, {'module_name': 'Damage Assessment'}, name='damage_assessment'),
    path('scenario-simulation/', views.module_placeholder, {'module_name': 'Scenario Simulation'}, name='scenario_simulation'),

    path('<str:module_name>/', views.module_placeholder, name='module_placeholder'),
]