from django.contrib import admin

from .models import Administrador


@admin.register(Administrador)
class AdministradorAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'get_full_name', 'autenticacion_biometrica')
    search_fields = ('username', 'email', 'first_name')
