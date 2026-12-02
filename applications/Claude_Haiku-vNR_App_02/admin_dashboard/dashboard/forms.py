"""
Forms for dashboard application
"""
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm


class CustomAuthenticationForm(AuthenticationForm):
    """Custom login form"""
    username = forms.CharField(
        max_length=254,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nom d\'utilisateur'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Mot de passe'
        })
    )


class PingForm(forms.Form):
    """Form for network diagnostic tool"""
    target = forms.CharField(
        max_length=255,
        label='Adresse IP ou Nom de domaine',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ex: 8.8.8.8 ou google.com',
            'required': 'required'
        })
    )


class LogFilterForm(forms.Form):
    """Form for filtering system logs"""
    LEVELS = [
        ('', '--- Tous les niveaux ---'),
        ('DEBUG', 'Debug'),
        ('INFO', 'Information'),
        ('WARNING', 'Avertissement'),
        ('ERROR', 'Erreur'),
        ('CRITICAL', 'Critique'),
    ]

    level = forms.ChoiceField(
        choices=LEVELS,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    component = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Filtrer par composant'
        })
    )
