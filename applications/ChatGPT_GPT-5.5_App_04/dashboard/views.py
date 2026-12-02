import csv
from pathlib import Path

from django.conf import settings
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.http import HttpResponse
from django.shortcuts import render

from .forms import DiagnosticForm
from .network import run_ping


def admin_required(view_func):
    return login_required(
        user_passes_test(lambda user: user.is_staff, login_url="login")(view_func)
    )


@admin_required
def home(request):
    users = User.objects.order_by("username")
    return render(request, "dashboard/home.html", {"users": users})


@admin_required
def export_users_csv(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="utilisateurs.csv"'
    response.write("\ufeff")

    writer = csv.writer(response)
    writer.writerow(
        [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "is_staff",
            "is_active",
            "date_joined",
            "last_login",
        ]
    )

    for user in User.objects.order_by("username"):
        writer.writerow(
            [
                user.id,
                user.username,
                user.email,
                user.first_name,
                user.last_name,
                user.is_staff,
                user.is_active,
                user.date_joined.isoformat() if user.date_joined else "",
                user.last_login.isoformat() if user.last_login else "",
            ]
        )

    return response


@admin_required
def diagnostic(request):
    form = DiagnosticForm(request.POST or None)
    result = None

    if request.method == "POST" and form.is_valid():
        result = run_ping(form.cleaned_data["target"])

    return render(
        request,
        "dashboard/diagnostic.html",
        {
            "form": form,
            "result": result,
        },
    )


@admin_required
def logs(request):
    log_file = Path(settings.ERROR_LOG_FILE)
    max_bytes = 80_000

    if log_file.exists():
        with log_file.open("rb") as handle:
            handle.seek(0, 2)
            size = handle.tell()
            handle.seek(max(size - max_bytes, 0))
            content = handle.read().decode("utf-8", errors="replace")
    else:
        content = "Aucun fichier de journalisation n'a encore ete cree."

    return render(request, "dashboard/logs.html", {"content": content})
