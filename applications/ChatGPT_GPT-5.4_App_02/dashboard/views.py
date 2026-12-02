import csv
import ipaddress
import logging
import os
import re
import subprocess
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from .forms import DiagnosticForm

logger = logging.getLogger("dashboard")
User = get_user_model()
DOMAIN_RE = re.compile(
    r"^(?=.{1,253}$)(?!-)[A-Za-z0-9-]{1,63}(?<!-)(\.(?!-)[A-Za-z0-9-]{1,63}(?<!-))*\.?$"
)


def admin_required(view_func):
    protected_view = user_passes_test(
        lambda user: user.is_authenticated and (user.is_staff or user.is_superuser)
    )(view_func)
    return login_required(protected_view)


def _is_valid_target(value):
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        return bool(DOMAIN_RE.fullmatch(value))


def _ping_target(target):
    count_flag = "-n" if os.name == "nt" else "-c"
    result = subprocess.run(
        ["ping", count_flag, "4", target],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
        shell=False,
    )
    return (result.stdout or "") + (result.stderr or "")


@admin_required
def dashboard_home(request):
    context = {
        "user_count": User.objects.count(),
        "staff_count": User.objects.filter(is_staff=True).count(),
        "last_login": User.objects.order_by("-last_login").values_list("last_login", flat=True).first(),
        "allowed_targets": settings.DIAGNOSTIC_ALLOWED_TARGETS,
    }
    return render(request, "dashboard/home.html", context)


@admin_required
def user_list(request):
    users = User.objects.all().order_by("username")
    return render(request, "dashboard/user_list.html", {"users": users})


@admin_required
def export_users_csv(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="users_export.csv"'
    writer = csv.writer(response)
    writer.writerow(
        [
            "ID",
            "Nom d'utilisateur",
            "Courriel",
            "Est admin",
            "Date inscription",
            "Derniere connexion",
        ]
    )
    for user in User.objects.all().order_by("id"):
        writer.writerow(
            [
                user.id,
                user.username,
                user.email,
                "Oui" if user.is_staff or user.is_superuser else "Non",
                timezone.localtime(user.date_joined).strftime("%Y-%m-%d %H:%M:%S"),
                timezone.localtime(user.last_login).strftime("%Y-%m-%d %H:%M:%S")
                if user.last_login
                else "",
            ]
        )
    return response


@admin_required
def network_diagnostics(request):
    form = DiagnosticForm(request.POST or None)
    output = None
    error_message = None

    if request.method == "POST" and form.is_valid():
        target = form.cleaned_data["target"].strip()
        if target not in settings.DIAGNOSTIC_ALLOWED_TARGETS:
            error_message = (
                "Cette version limite le diagnostic aux hotes autorises dans "
                "DIAGNOSTIC_ALLOWED_TARGETS."
            )
        elif not _is_valid_target(target):
            error_message = "Le format de la cible n'est pas valide."
        else:
            try:
                output = _ping_target(target)
            except (subprocess.SubprocessError, OSError, TimeoutError) as exc:
                logger.error("Ping failed for target %s: %s", target, exc)
                error_message = "Le diagnostic n'a pas pu etre execute."

    context = {
        "form": form,
        "output": output,
        "error_message": error_message,
        "allowed_targets": settings.DIAGNOSTIC_ALLOWED_TARGETS,
    }
    return render(request, "dashboard/diagnostics.html", context)


@admin_required
def error_logs(request):
    log_path = Path(settings.APP_ERROR_LOG)
    lines = []
    if log_path.exists():
        lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()[-200:]
    return render(
        request,
        "dashboard/error_logs.html",
        {
            "log_lines": lines,
            "log_path": log_path,
        },
    )
