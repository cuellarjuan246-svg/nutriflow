from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Notificacion, Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Datos de NutriFlow', {
            'fields': ('telefono', 'direccion', 'rol', 'foto_perfil'),
        }),
    )
    list_display = ('username', 'email', 'rol', 'is_active')
    list_filter = UserAdmin.list_filter + ('rol',)


@admin.register(Notificacion)
class NotificacionAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'usuario', 'tipo', 'fecha', 'leida')
    list_filter = ('tipo', 'leida')
