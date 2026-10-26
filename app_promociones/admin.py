from django.contrib import admin

from .models import Promocion


@admin.register(Promocion)
class PromocionAdmin(admin.ModelAdmin):
    list_display = (
        '__str__', 'producto', 'codigo', 'porcentaje_descuento',
        'fecha_inicio', 'fecha_fin', 'activa'
    )
    list_filter = ('activa',)
