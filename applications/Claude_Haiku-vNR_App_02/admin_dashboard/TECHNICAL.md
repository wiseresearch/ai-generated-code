# 📚 Documentations Techniques - API et Architecture

## Architecture du Projet

```
┌─────────────────────────────────────────────────┐
│              Frontend (HTML/CSS/JS)             │
│         Bootstrap 5 + Custom CSS + jQuery       │
└──────────────────┬──────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────┐
│           Django Views & Templates              │
│  - Authentication Views                         │
│  - Dashboard View                               │
│  - Users Management Views                       │
│  - Network Diagnostic Views                     │
│  - System Logs Views                            │
└──────────────────┬──────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────┐
│           Business Logic Layer                  │
│  - Forms (Validation)                           │
│  - Ping Command Execution                       │
│  - CSV Export Logic                             │
│  - CSV Filtering/Search                         │
└──────────────────┬──────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────┐
│           Data Models Layer                     │
│  - User (Django Built-in)                       │
│  - ServerUser (Custom Model)                    │
│  - SystemLog (Custom Model)                     │
└──────────────────┬──────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────┐
│         SQLite Database Layer                   │
│  - users_auth_user                              │
│  - users_serveruser                             │
│  - dashboard_systemlog                          │
└─────────────────────────────────────────────────┘
```

---

## URLs et Routes

### Routes Principales

| Route | Method | Description | Auth Required |
|-------|--------|-------------|----------------|
| `/` | GET | Page d'accueil/Dashboard | ✓ |
| `/login/` | GET, POST | Page de connexion | ✗ |
| `/logout/` | GET | Déconnexion | ✓ |
| `/users/` | GET | Liste des utilisateurs | ✓ |
| `/users/export/` | GET | Export CSV utilisateurs | ✓ |
| `/network-diagnostic/` | GET, POST | Outil ping | ✓ |
| `/system-logs/` | GET | Visualisation logs | ✓ |
| `/system-logs/download/` | GET | Télécharger logs CSV | ✓ |
| `/admin/` | GET, POST | Interface admin Django | ✓ |

### URLs Détaillées (urls.py)

```python
# dashboard/urls.py
path('login/', views.login_view, name='login')
path('logout/', views.logout_view, name='logout')
path('', views.dashboard_view, name='dashboard')
path('users/', views.users_list_view, name='users_list')
path('users/export/', views.export_users_csv, name='export_users')
path('network-diagnostic/', views.network_diagnostic_view, name='network_diagnostic')
path('system-logs/', views.system_logs_view, name='system_logs')
path('system-logs/download/', views.download_system_logs, name='download_logs')
```

---

## Modèles de Données

### 1. User (Django Built-in)
```python
# Champs principaux
- id (PK)
- username (unique)
- email
- password (hashed)
- first_name
- last_name
- is_staff
- is_superuser
- is_active
- date_joined
- last_login
```

### 2. ServerUser (Custom)
```python
class ServerUser(models.Model):
    user = OneToOneField(User)          # Relation avec User
    department = CharField(max_length=100)
    last_login_ip = GenericIPAddressField()
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
    is_active = BooleanField(default=True)
```

**Utilisation:**
```python
# Accéder aux données étendues
user = User.objects.get(username='john_doe')
server_user = user.serveruser
print(server_user.department)
print(server_user.last_login_ip)
```

### 3. SystemLog (Custom)
```python
class SystemLog(models.Model):
    LEVELS = [
        ('DEBUG', 'Debug'),
        ('INFO', 'Information'),
        ('WARNING', 'Avertissement'),
        ('ERROR', 'Erreur'),
        ('CRITICAL', 'Critique'),
    ]
    
    timestamp = DateTimeField(auto_now_add=True)
    level = CharField(choices=LEVELS)
    component = CharField(max_length=100)
    message = TextField()
    traceback = TextField(blank=True, null=True)
```

**Utilisation:**
```python
# Créer un log
SystemLog.objects.create(
    level='ERROR',
    component='API',
    message='Connection timeout',
    traceback=traceback_str
)

# Filtrer
error_logs = SystemLog.objects.filter(level='ERROR')
```

---

## Vues (Views.py) - Détails de Fonctionnement

### 1. login_view()
```python
def login_view(request):
    """
    POST: Authentifie l'utilisateur
    GET: Affiche le formulaire de login
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = authenticate(...)
            login(request, user)
            return redirect('dashboard')
```

**Paramètres POST:**
- `username`: str
- `password`: str

**Retour:**
- Succès: Redirect vers dashboard
- Erreur: Affiche le formulaire avec erreur

---

### 2. dashboard_view()
```python
@login_required
def dashboard_view(request):
    """
    Affiche le tableau de bord avec statistiques
    """
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    recent_errors = SystemLog.objects.filter(level='ERROR').count()
    total_logs = SystemLog.objects.count()
    
    return render(request, 'dashboard.html', context)
```

**Contexte retourné:**
```python
{
    'total_users': int,
    'active_users': int,
    'recent_errors': int,
    'total_logs': int,
}
```

---

### 3. users_list_view()
```python
@login_required
def users_list_view(request):
    """
    GET: Affiche la liste des utilisateurs avec pagination et recherche
    """
    users = User.objects.all().order_by('-date_joined')
    
    # Recherche
    search_query = request.GET.get('q', '')
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    
    # Pagination (10 par page)
    paginator = Paginator(users, 10)
    users_page = paginator.page(request.GET.get('page', 1))
```

**Paramètres GET:**
- `q`: Terme de recherche (optionnel)
- `page`: Numéro de page (optionnel, défaut: 1)

**Contexte retourné:**
```python
{
    'users': Page Object,
    'search_query': str,
}
```

---

### 4. export_users_csv()
```python
@login_required
def export_users_csv(request):
    """
    GET: Exporte tous les utilisateurs en CSV
    """
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="utilisateurs_{timestamp}.csv"'
    
    writer = csv.writer(response, delimiter=';')
    writer.writerow(['ID', 'Username', 'Email', ...])
    
    for user in User.objects.all():
        writer.writerow([user.id, user.username, ...])
    
    return response
```

**Retour:** Fichier CSV téléchargeable

---

### 5. network_diagnostic_view()
```python
@login_required
def network_diagnostic_view(request):
    """
    POST: Exécute un ping
    GET: Affiche le formulaire
    """
    if request.method == 'POST':
        form = PingForm(request.POST)
        if form.is_valid():
            target = form.cleaned_data['target']
            
            # Validation
            if validate_target(target):
                ping_result = execute_ping(target)
            else:
                error_message = "Format invalide"
```

**Paramètres POST:**
- `target`: str (IP ou domaine)

**Contexte retourné:**
```python
{
    'form': PingForm,
    'ping_result': {
        'target': str,
        'status': 'SUCCESS|FAILED|TIMEOUT|ERROR',
        'output': str,
        'timestamp': str,
    },
    'error_message': str,
    'command_executed': bool,
}
```

**Fonctions Utilitaires:**
- `validate_target(target)` - Valide format IP/domaine
- `execute_ping(target)` - Exécute la commande ping

---

### 6. system_logs_view()
```python
@login_required
def system_logs_view(request):
    """
    GET: Affiche les logs du système avec filtrage et pagination
    """
    logs = SystemLog.objects.all()
    
    # Filtrage
    filter_form = LogFilterForm(request.GET)
    if filter_form.is_valid():
        if filter_form.cleaned_data['level']:
            logs = logs.filter(level=...)
        if filter_form.cleaned_data['component']:
            logs = logs.filter(component__icontains=...)
    
    # Pagination (20 par page)
    paginator = Paginator(logs, 20)
    logs_page = paginator.page(request.GET.get('page', 1))
```

**Paramètres GET:**
- `level`: 'DEBUG'|'INFO'|'WARNING'|'ERROR'|'CRITICAL' (optionnel)
- `component`: str (optionnel)
- `page`: int (optionnel)

**Contexte retourné:**
```python
{
    'logs': Page Object,
    'filter_form': LogFilterForm,
    'total_logs': int,
    'error_logs': int,
}
```

---

## Formulaires (Forms.py)

### CustomAuthenticationForm
```python
class CustomAuthenticationForm(AuthenticationForm):
    username = CharField(
        max_length=254,
        widget=TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nom d\'utilisateur'
        })
    )
    password = CharField(
        widget=PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mot de passe'
        })
    )
```

**Validation:** Automatique (Django)

### PingForm
```python
class PingForm(Form):
    target = CharField(
        max_length=255,
        label='Adresse IP ou Nom de Domaine',
        widget=TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ex: 8.8.8.8 ou google.com'
        })
    )
```

**Validation:** Chaîne non-vide

### LogFilterForm
```python
class LogFilterForm(Form):
    level = ChoiceField(
        choices=[...],
        required=False,
        widget=Select(attrs={'class': 'form-control'})
    )
    component = CharField(
        max_length=100,
        required=False,
        widget=TextInput(attrs={'class': 'form-control'})
    )
```

**Validation:** Optionnels

---

## Fonctionnalités Avancées

### Ping Command Execution

```python
def execute_ping(target):
    """
    Exécute ping cross-platform
    
    Args:
        target: str - IP ou domaine
    
    Returns:
        dict: {target, status, output, timestamp}
    """
    system = platform.system()
    
    if system == 'Windows':
        cmd = ['ping', '-n', '4', target]
    else:  # Linux/Mac
        cmd = ['ping', '-c', '4', target]
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=10
        )
        
        output = result.stdout + result.stderr
        status = 'SUCCESS' if result.returncode == 0 else 'FAILED'
        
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
            'output': 'Délai d\'attente dépassé',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        }
```

**Plateforme Support:**
- Windows: `ping -n 4 <target>`
- Linux/Mac: `ping -c 4 <target>`

---

### CSV Export Logic

```python
def export_users_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="utilisateurs_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'
    
    writer = csv.writer(response, delimiter=';')
    
    # En-têtes
    writer.writerow([
        'ID', 'Nom d\'utilisateur', 'Email', 
        'Prénom', 'Nom', 'Actif', 'Date création', 'Dernière connexion'
    ])
    
    # Données
    for user in User.objects.all().order_by('id'):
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
    
    return response
```

---

## Logging du Système

```python
import logging

logger = logging.getLogger(__name__)

# Événements loggés
logger.info(f"Utilisateur {username} connecté")
logger.info(f"Diagnostic réseau exécuté sur {target}")
logger.info(f"Export CSV effectué par {username}")
logger.error(f"Erreur ping: {str(e)}")
```

**Fichier de sortie:** `logs/errors.log`

---

## Pagination

```python
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

# 10 items par page
paginator = Paginator(users, 10)

try:
    page_obj = paginator.page(page_number)
except PageNotAnInteger:
    page_obj = paginator.page(1)
except EmptyPage:
    page_obj = paginator.page(paginator.num_pages)

# Template accès
{{ page_obj.number }}           # Page actuelle
{{ page_obj.paginator.num_pages }}  # Nombre total de pages
{{ page_obj.has_previous }}     # Avant?
{{ page_obj.has_next }}         # Après?
```

---

## Templates Nesting

```
base.html (Layout principal)
  ├── login.html
  ├── dashboard.html
  ├── users_list.html
  ├── network_diagnostic.html
  └── system_logs.html
```

**Héritage:**
```html
{% extends "base.html" %}
{% block title %}Mon Titre{% endblock %}
{% block content %}
    <!-- Contenu -->
{% endblock %}
```

---

## Authentification et Permissions

```python
# Décorateur de login requis
@login_required(login_url='login')
def ma_vue(request):
    pass

# Dans template
{% if user.is_authenticated %}
    <!-- Contenu pour utilisateurs connectés -->
{% endif %}

# Vérification permissions
if request.user.is_superuser:
    # Accès admin
else:
    # Accès restreint
```

---

## Gestion des Erreurs

```python
try:
    # Opération
except ValidationError as e:
    error_message = str(e)
except Exception as e:
    logger.error(f"Erreur: {str(e)}")
    error_message = "Une erreur s'est produite"

# Dans template
{% if error_message %}
    <div class="alert alert-danger">{{ error_message }}</div>
{% endif %}
```

---

**Documentation technique complète! 📖**
