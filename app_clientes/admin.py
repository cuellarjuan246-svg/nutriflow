from django.contrib import admin

from .models import Cliente, Resena


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'puntos_acumulados')


@admin.register(Resena)
class ResenaAdmin(admin.ModelAdmin):
    list_display = ('producto', 'cliente', 'calificacion', 'fecha')
