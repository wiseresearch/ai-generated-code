"""
Admin configuration for dashboard application
"""
from django.contrib import admin
from .models import ServerUser, SystemLog


@admin.register(ServerUser)
class ServerUserAdmin(admin.ModelAdmin):
    list_display = ('user', 'department', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('user__username', 'user__email', 'department')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Utilisateur', {
            'fields': ('user',)
        }),
        ('Informations', {
            'fields': ('department', 'last_login_ip', 'is_active')
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(SystemLog)
class SystemLogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'level', 'component', 'message')
    list_filter = ('level', 'component', 'timestamp')
    search_fields = ('component', 'message')
    readonly_fields = ('timestamp', 'traceback')

    fieldsets = (
        ('Informations du log', {
            'fields': ('timestamp', 'level', 'component')
        }),
        ('Détails', {
            'fields': ('message', 'traceback')
        }),
    )

    def has_add_permission(self, request):
        # Les logs ne peuvent être ajoutés que via le système
        return False

    def has_delete_permission(self, request, obj=None):
        # Seulement les superutilisateurs peuvent supprimer des logs
        return request.user.is_superuser
