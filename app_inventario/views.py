from django.shortcuts import render

from app_productos.models import Producto
from app_usuarios.decorators import rol_requerido


@rol_requerido('administrador')
def stock_bajo(request):
    productos = (
        Producto.objects.filter(stock__lte=Producto.UMBRAL_STOCK_BAJO)
        .select_related('categoria')
        .order_by('stock')
    )
    return render(
        request,
        'app_inventario/inventario.html',
        {'productos': productos, 'umbral': Producto.UMBRAL_STOCK_BAJO, 'seccion': 'inventario'}
    )
