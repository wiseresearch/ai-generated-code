from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard_home, name="dashboard"),
    path("users/", views.user_list, name="user_list"),
    path("users/export/", views.export_users_csv, name="export_users_csv"),
    path("diagnostics/", views.network_diagnostics, name="network_diagnostics"),
    path("logs/", views.error_logs, name="error_logs"),
]
