from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from app_productos.models import Producto
from app_usuarios.decorators import rol_requerido

from .models import Promocion


@rol_requerido('administrador')
def lista(request):
    promociones = Promocion.objects.select_related('producto')
    productos = Producto.objects.all()
    return render(
        request,
        'app_promociones/promociones.html',
        {'promociones': promociones, 'productos': productos, 'seccion': 'promociones'}
    )


@rol_requerido('administrador')
def crear(request):
    if request.method == 'POST':
        producto_id = request.POST.get('producto') or None
        Promocion.objects.create(
            producto_id=producto_id,
            codigo=request.POST.get('codigo', '').strip().upper(),
            porcentaje_descuento=request.POST.get('porcentaje_descuento', 0),
            fecha_inicio=request.POST.get('fecha_inicio'),
            fecha_fin=request.POST.get('fecha_fin'),
            activa=bool(request.POST.get('activa')),
        )
        messages.success(request, 'Promoción creada correctamente.')
    return redirect('app_promociones:lista')


@rol_requerido('administrador')
def activar_desactivar(request, pk):
    promocion = get_object_or_404(Promocion, pk=pk)
    if request.method == 'POST':
        if promocion.activa:
            promocion.desactivar()
        else:
            promocion.activar()
    return redirect('app_promociones:lista')


@rol_requerido('administrador')
def eliminar(request, pk):
    promocion = get_object_or_404(Promocion, pk=pk)
    if request.method == 'POST':
        promocion.delete()
        messages.success(request, 'Promoción eliminada.')
    return redirect('app_promociones:lista')
