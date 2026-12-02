from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('users/', views.users_list_view, name='users_list'),
    path('users/export/', views.export_users_csv, name='export_users_csv'),
    path('network/', views.network_diagnostic_view, name='network_diagnostic'),
    path('logs/', views.error_logs_view, name='error_logs'),
]
