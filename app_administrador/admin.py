from django.contrib import admin

from .models import Administrador


@admin.register(Administrador)
class AdministradorAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'autenticacion_biometrica')
