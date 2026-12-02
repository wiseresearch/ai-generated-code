from django.urls import path

from . import views


app_name = "dashboard"

urlpatterns = [
    path("", views.home, name="home"),
    path("users/export.csv", views.export_users_csv, name="export_users_csv"),
    path("diagnostic/", views.diagnostic, name="diagnostic"),
    path("logs/", views.logs, name="logs"),
]
