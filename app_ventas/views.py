from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import Venta

TEMPLATE = 'app_ventas/ventas.html'


def _base_de(usuario):
    if usuario.rol == 'administrador':
        return 'base_admin.html'
    if usuario.rol == 'vendedor':
        return 'base_pos.html'
    return 'base_tienda.html'


@login_required
def comprobante(request, pk):
    venta = get_object_or_404(Venta.objects.select_related('cliente', 'vendedor'), pk=pk)
    usuario = request.user
    puede_ver = (
        usuario.rol == 'administrador'
        or venta.cliente_id == usuario.id
        or venta.vendedor_id == usuario.id
    )
    if not puede_ver:
        messages.error(request, 'No tienes acceso a ese comprobante.')
        return redirect('app_usuarios:login')
    return render(request, TEMPLATE, {
        'vista': 'comprobante', 'venta': venta, 'base_template': _base_de(usuario), 'seccion': 'compras',
    })


@login_required
def historial(request):
    usuario = request.user
    ventas = Venta.objects.select_related('cliente', 'vendedor').prefetch_related('detalles')

    if usuario.rol == 'cliente':
        ventas = ventas.filter(cliente=usuario)
    elif usuario.rol == 'vendedor':
        ventas = ventas.filter(vendedor=usuario)
    elif usuario.rol != 'administrador':
        ventas = ventas.none()

    return render(request, TEMPLATE, {
        'vista': 'historial', 'ventas': ventas, 'base_template': _base_de(usuario), 'seccion': 'compras',
    })


@login_required
def anular_venta(request, pk):
    venta = get_object_or_404(Venta, pk=pk)
    usuario = request.user
    puede_anular = (
        usuario.rol == 'administrador'
        or venta.vendedor_id == usuario.id
        or (usuario.rol == 'cliente' and venta.cliente_id == usuario.id)
    )
    if not puede_anular:
        messages.error(request, 'No puedes anular esta venta.')
        return redirect('app_ventas:historial')

    if request.method == 'POST':
        venta.anular()
        messages.success(request, f'Venta #{venta.pk} anulada.')
    return redirect('app_ventas:historial')
