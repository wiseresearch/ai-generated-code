"""
URL configuration for dashboard application
"""
from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.dashboard_view, name='dashboard'),
    path('users/', views.users_list_view, name='users_list'),
    path('users/export/', views.export_users_csv, name='export_users'),
    path('network-diagnostic/', views.network_diagnostic_view, name='network_diagnostic'),
    path('system-logs/', views.system_logs_view, name='system_logs'),
    path('system-logs/download/', views.download_system_logs, name='download_logs'),
]
