from django.contrib import admin

from .models import Cliente, Resena


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'get_full_name', 'puntos_acumulados')
    search_fields = ('username', 'email', 'first_name')


@admin.register(Resena)
class ResenaAdmin(admin.ModelAdmin):
    list_display = ('producto', 'cliente', 'calificacion', 'fecha')
