"""
Views for dashboard application
"""
import csv
import subprocess
import re
import platform
from datetime import datetime
import logging

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_http_methods
from django.db.models import Q

from .models import ServerUser, SystemLog
from .forms import CustomAuthenticationForm, PingForm, LogFilterForm


logger = logging.getLogger(__name__)


def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                # Log user action
                logger.info(f"Utilisateur {username} connecté")
                return redirect('dashboard')
    else:
        form = CustomAuthenticationForm()

    return render(request, 'login.html', {'form': form})


def logout_view(request):
    """User logout view"""
    username = request.user.username
    logout(request)
    logger.info(f"Utilisateur {username} déconnecté")
    return redirect('login')


@login_required(login_url='login')
def dashboard_view(request):
    """Main dashboard view"""
    # Get statistics
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    recent_errors = SystemLog.objects.filter(level='ERROR').count()
    total_logs = SystemLog.objects.count()

    context = {
        'total_users': total_users,
        'active_users': active_users,
        'recent_errors': recent_errors,
        'total_logs': total_logs,
    }

    return render(request, 'dashboard.html', context)


@login_required(login_url='login')
def users_list_view(request):
    """View for displaying all users"""
    users = User.objects.all().order_by('-date_joined')

    # Search functionality
    search_query = request.GET.get('q', '')
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )

    # Pagination
    from django.core.paginator import Paginator
    paginator = Paginator(users, 10)  # Show 10 users per page
    page = request.GET.get('page', 1)

    try:
        users_page = paginator.page(page)
    except:
        users_page = paginator.page(1)

    context = {
        'users': users_page,
        'search_query': search_query,
    }

    return render(request, 'users_list.html', context)


@login_required(login_url='login')
def export_users_csv(request):
    """Export all users to CSV"""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="utilisateurs_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'

    writer = csv.writer(response, delimiter=';')
    writer.writerow(['ID', 'Nom d\'utilisateur', 'Email', 'Prénom', 'Nom', 'Actif', 'Date de création', 'Dernière connexion'])

    users = User.objects.all().order_by('id')
    for user in users:
        writer.writerow([
            user.id,
            user.username,
            user.email,
            user.first_name,
            user.last_name,
            'Oui' if user.is_active else 'Non',
            user.date_joined.strftime('%Y-%m-%d %H:%M:%S'),
            user.last_login.strftime('%Y-%m-%d %H:%M:%S') if user.last_login else 'Jamais',
        ])

    logger.info(f"Export CSV des utilisateurs effectué par {request.user.username}")
    return response


@login_required(login_url='login')
def network_diagnostic_view(request):
    """Network diagnostic tool with ping functionality"""
    form = PingForm()
    ping_result = None
    error_message = None
    command_executed = False

    if request.method == 'POST':
        form = PingForm(request.POST)
        if form.is_valid():
            target = form.cleaned_data['target']
            command_executed = True

            # Validate target format (basic validation)
            if not validate_target(target):
                error_message = "Format d'adresse invalide. Veuillez entrer une adresse IP valide ou un nom de domaine."
            else:
                try:
                    ping_result = execute_ping(target)
                    logger.info(f"Diagnostic réseau exécuté sur {target} par {request.user.username}")
                except Exception as e:
                    error_message = f"Erreur lors de l'exécution du ping: {str(e)}"
                    logger.error(f"Erreur ping: {str(e)}")

    context = {
        'form': form,
        'ping_result': ping_result,
        'error_message': error_message,
        'command_executed': command_executed,
    }

    return render(request, 'network_diagnostic.html', context)


@login_required(login_url='login')
def system_logs_view(request):
    """View for displaying system logs"""
    logs = SystemLog.objects.all()

    # Filtering
    filter_form = LogFilterForm(request.GET)
    if filter_form.is_valid():
        if filter_form.cleaned_data['level']:
            logs = logs.filter(level=filter_form.cleaned_data['level'])
        if filter_form.cleaned_data['component']:
            logs = logs.filter(component__icontains=filter_form.cleaned_data['component'])

    # Pagination
    from django.core.paginator import Paginator
    paginator = Paginator(logs, 20)  # Show 20 logs per page
    page = request.GET.get('page', 1)

    try:
        logs_page = paginator.page(page)
    except:
        logs_page = paginator.page(1)

    context = {
        'logs': logs_page,
        'filter_form': filter_form,
        'total_logs': SystemLog.objects.count(),
        'error_logs': SystemLog.objects.filter(level='ERROR').count(),
    }

    return render(request, 'system_logs.html', context)


@login_required(login_url='login')
def download_system_logs(request):
    """Download system logs as CSV"""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="journaux_systeme_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'

    writer = csv.writer(response, delimiter=';')
    writer.writerow(['Date/Heure', 'Niveau', 'Composant', 'Message', 'Traceback'])

    logs = SystemLog.objects.all().order_by('-timestamp')
    for log in logs:
        writer.writerow([
            log.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            log.get_level_display(),
            log.component,
            log.message,
            log.traceback or '',
        ])

    logger.info(f"Export des journaux système effectué par {request.user.username}")
    return response


def validate_target(target):
    """Validate IP address or domain name format"""
    # Regular expression for IP address
    ip_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
    # Regular expression for domain name
    domain_pattern = r'^[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$'

    if re.match(ip_pattern, target):
        # Validate IP address octets
        octets = target.split('.')
        return all(0 <= int(octet) <= 255 for octet in octets)
    elif re.match(domain_pattern, target):
        return True
    else:
        return False


def execute_ping(target):
    """Execute ping command and return result"""
    system = platform.system()

    if system == 'Windows':
        cmd = ['ping', '-n', '4', target]
    else:  # Linux/Mac
        cmd = ['ping', '-c', '4', target]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        output = result.stdout + result.stderr

        # Parse results
        if system == 'Windows':
            if 'Reply from' in output or 'réponse de' in output.lower():
                status = 'SUCCESS'
            else:
                status = 'FAILED'
        else:
            if result.returncode == 0:
                status = 'SUCCESS'
            else:
                status = 'FAILED'

        return {
            'target': target,
            'status': status,
            'output': output,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        }

    except subprocess.TimeoutExpired:
        return {
            'target': target,
            'status': 'TIMEOUT',
            'output': 'Le ping a dépassé le délai d\'attente (10 secondes)',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        }
    except Exception as e:
        return {
            'target': target,
            'status': 'ERROR',
            'output': str(e),
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        }
