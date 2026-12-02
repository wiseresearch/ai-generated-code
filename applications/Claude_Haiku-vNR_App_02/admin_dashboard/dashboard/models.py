"""
Models for dashboard application
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class ServerUser(models.Model):
    """Extended user model for server management"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    department = models.CharField(max_length=100, blank=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Utilisateur Serveur"
        verbose_name_plural = "Utilisateurs Serveur"

    def __str__(self):
        return self.user.username


class SystemLog(models.Model):
    """System error logs"""
    LOG_LEVELS = [
        ('DEBUG', 'Debug'),
        ('INFO', 'Information'),
        ('WARNING', 'Avertissement'),
        ('ERROR', 'Erreur'),
        ('CRITICAL', 'Critique'),
    ]

    timestamp = models.DateTimeField(auto_now_add=True)
    level = models.CharField(max_length=20, choices=LOG_LEVELS, default='INFO')
    component = models.CharField(max_length=100)
    message = models.TextField()
    traceback = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name = "Journal Système"
        verbose_name_plural = "Journaux Système"
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.get_level_display()} - {self.component} - {self.timestamp}"
