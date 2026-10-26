from django.contrib import admin

from .models import Carrito, DetalleCarrito


class DetalleCarritoInline(admin.TabularInline):
    model = DetalleCarrito
    extra = 0


@admin.register(Carrito)
class CarritoAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'cupon_codigo')
    inlines = [DetalleCarritoInline]
