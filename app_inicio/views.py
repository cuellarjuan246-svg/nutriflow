from django.db.models import Avg
from django.shortcuts import redirect, render

from app_categorias.models import Categoria
from app_productos.models import Producto
from app_productos.views import con_promocion

TEMPLATE = 'app_inicio/inicio.html'


def inicio(request):
    if request.user.is_authenticated and request.user.rol != 'cliente':
        if request.user.rol == 'vendedor':
            return redirect('app_vendedor:punto_de_venta')
        if request.user.rol == 'administrador':
            return redirect('app_administrador:dashboard')

    productos = (
        Producto.objects.filter(estado=True)
        .select_related('categoria')
        .annotate(rating=Avg('resena__calificacion'))
        .order_by('-fecha_registro')[:8]
    )

    contexto = {
        'vista': 'inicio',
        'base_template': 'base_tienda.html',
        'seccion': 'inicio',
        'categorias': Categoria.objects.all(),
        'items': con_promocion(productos),
    }
    return render(request, TEMPLATE, contexto)
