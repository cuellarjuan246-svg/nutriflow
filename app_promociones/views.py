from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from app_productos.models import Producto
from app_usuarios.decorators import rol_requerido
from app_usuarios.validaciones import campos_faltantes, mensaje_campos_faltantes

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
        producto_id = request.POST.get('producto') or ''
        codigo = request.POST.get('codigo', '').strip().upper()
        porcentaje = request.POST.get('porcentaje_descuento', '').strip()
        fecha_inicio = request.POST.get('fecha_inicio', '').strip()
        fecha_fin = request.POST.get('fecha_fin', '').strip()

        faltantes = campos_faltantes([
            ('% Descuento', porcentaje),
            ('Fecha inicio', fecha_inicio),
            ('Fecha fin', fecha_fin),
        ])

        if faltantes:
            messages.error(request, mensaje_campos_faltantes(faltantes))
        elif not producto_id and not codigo:
            messages.error(
                request,
                'Debes elegir un producto o escribir un código de cupón '
                '(al menos uno de los dos es obligatorio).'
            )
        elif fecha_fin < fecha_inicio:
            messages.error(request, 'La fecha fin no puede ser anterior a la fecha inicio.')
        else:
            Promocion.objects.create(
                producto_id=producto_id or None,
                codigo=codigo,
                porcentaje_descuento=porcentaje,
                fecha_inicio=fecha_inicio,
                fecha_fin=fecha_fin,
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
