from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # User Authentication
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # User Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Module Navigation Routes (8 Synopsis Modules)
    path('flood-risk/', views.module_placeholder, {'module_name': 'Flood Risk Assessment'}, name='flood_risk'),
    path('alerts/', views.module_placeholder, {'module_name': 'Emergency Alerts'}, name='emergency_alerts'),
    path('evacuation-rescue/', views.module_placeholder, {'module_name': 'Evacuation and Rescue'}, name='evacuation_rescue'),
    path('relief-camps/', views.module_placeholder, {'module_name': 'Relief Camp Management'}, name='relief_camps'),
    path('supply-tracking/', views.module_placeholder, {'module_name': 'Relief Supply Tracking'}, name='supply_tracking'),
    path('road-reports/', views.module_placeholder, {'module_name': 'Road Condition Reports'}, name='road_reports'),
    path('water-safety/', views.module_placeholder, {'module_name': 'Post-Flood Water Safety'}, name='water_safety'),
    path('simulation/', views.module_placeholder, {'module_name': 'Flood Scenario Simulation'}, name='scenario_simulation'),
]