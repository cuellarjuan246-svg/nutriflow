from django.contrib import admin

from .models import Pago


@admin.register(Pago)
class PagoAdmin(admin.ModelAdmin):
    list_display = ('venta', 'metodo', 'monto', 'fecha')
    list_filter = ('metodo',)
