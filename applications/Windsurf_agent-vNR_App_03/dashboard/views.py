import csv
import subprocess
import os
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import HttpResponse
from django.conf import settings
from django.contrib import messages


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
    
    return render(request, 'dashboard/login.html')


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard_view(request):
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    staff_users = User.objects.filter(is_staff=True).count()
    
    context = {
        'total_users': total_users,
        'active_users': active_users,
        'staff_users': staff_users,
    }
    return render(request, 'dashboard/dashboard.html', context)


@login_required
def users_list_view(request):
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'dashboard/users_list.html', {'users': users})


@login_required
def export_users_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="utilisateurs.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['ID', 'Nom d\'utilisateur', 'Email', 'Prénom', 'Nom', 'Actif', 'Staff', 'Date d\'inscription'])
    
    users = User.objects.all().order_by('-date_joined')
    for user in users:
        writer.writerow([
            user.id,
            user.username,
            user.email,
            user.first_name,
            user.last_name,
            'Oui' if user.is_active else 'Non',
            'Oui' if user.is_staff else 'Non',
            user.date_joined.strftime('%Y-%m-%d %H:%M:%S'),
        ])
    
    return response


@login_required
def network_diagnostic_view(request):
    ping_result = None
    target = None
    
    if request.method == 'POST':
        target = request.POST.get('target')
        if target:
            try:
                # Execute ping command
                result = subprocess.run(
                    ['ping', '-n', '4', target],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                ping_result = result.stdout
                if result.stderr:
                    ping_result += f"\nErreur: {result.stderr}"
            except subprocess.TimeoutExpired:
                ping_result = "Erreur: Le délai d'attente a été dépassé."
            except Exception as e:
                ping_result = f"Erreur lors de l'exécution du ping: {str(e)}"
    
    return render(request, 'dashboard/network_diagnostic.html', {
        'ping_result': ping_result,
        'target': target,
    })


@login_required
def error_logs_view(request):
    log_file_path = os.path.join(settings.BASE_DIR, 'logs', 'error.log')
    logs_content = "Aucun journal d'erreur disponible."
    
    if os.path.exists(log_file_path):
        try:
            with open(log_file_path, 'r', encoding='utf-8') as f:
                logs_content = f.read()
        except Exception as e:
            logs_content = f"Erreur lors de la lecture des logs: {str(e)}"
    
    return render(request, 'dashboard/error_logs.html', {'logs_content': logs_content})
