from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from app_productos.models import Producto
from app_productos.templatetags.nutriflow_extras import peso
from app_usuarios.decorators import rol_requerido
from app_usuarios.models import Notificacion
from app_usuarios.validaciones import campos_faltantes, mensaje_campos_faltantes

from .models import Carrito, DetalleCarrito


def _mensaje_sin_stock(producto):
    if producto.stock == 1:
        return f'No hay suficiente stock de "{producto.nombre}": solo queda 1 unidad disponible.'
    return (
        f'No hay suficiente stock de "{producto.nombre}": '
        f'solo quedan {producto.stock} unidades disponibles.'
    )


def _carrito_de(request):
    carrito, _creado = Carrito.objects.get_or_create(usuario=request.user)
    return carrito


@rol_requerido('cliente', 'vendedor', 'administrador')
def agregar(request, producto_id):
    from app_promociones.models import precio_con_descuento

    producto = get_object_or_404(Producto, pk=producto_id, estado=True)
    if request.method == 'POST':
        carrito = _carrito_de(request)
        detalle = carrito.detalles.filter(producto=producto).first()
        cantidad_actual = detalle.cantidad if detalle else 0

        if cantidad_actual + 1 > producto.stock:
            messages.error(request, _mensaje_sin_stock(producto))
        elif detalle:
            detalle.cantidad += 1
            detalle.save(update_fields=['cantidad'])
            messages.success(request, f'{producto.nombre} agregado al carrito.')
        else:
            DetalleCarrito.objects.create(
                carrito=carrito,
                producto=producto,
                cantidad=1,
                precio_unitario=precio_con_descuento(producto),
            )
            messages.success(request, f'{producto.nombre} agregado al carrito.')
    return redirect(request.META.get('HTTP_REFERER') or 'app_productos:catalogo')


@rol_requerido('cliente')
def ver(request):
    carrito = _carrito_de(request)
    return render(request, 'app_carrito/carrito.html', {'carrito': carrito, 'seccion': 'carrito'})


@rol_requerido('cliente', 'vendedor', 'administrador')
def modificar_cantidad(request, detalle_id):
    detalle = get_object_or_404(DetalleCarrito, pk=detalle_id, carrito__usuario=request.user)
    if request.method == 'POST':
        accion = request.POST.get('accion')
        if accion == 'incrementar':
            if detalle.cantidad + 1 > detalle.producto.stock:
                messages.error(request, _mensaje_sin_stock(detalle.producto))
            else:
                detalle.cantidad += 1
                detalle.save(update_fields=['cantidad'])
        elif accion == 'decrementar':
            if detalle.cantidad <= 1:
                detalle.delete()
            else:
                detalle.cantidad -= 1
                detalle.save(update_fields=['cantidad'])
    destino = request.META.get('HTTP_REFERER')
    return redirect(destino) if destino else redirect('app_carrito:ver')


@rol_requerido('cliente', 'vendedor', 'administrador')
def eliminar(request, detalle_id):
    detalle = get_object_or_404(DetalleCarrito, pk=detalle_id, carrito__usuario=request.user)
    if request.method == 'POST':
        detalle.delete()
    destino = request.META.get('HTTP_REFERER')
    return redirect(destino) if destino else redirect('app_carrito:ver')


@rol_requerido('cliente', 'vendedor')
def aplicar_cupon(request):
    from app_promociones.models import Promocion

    carrito = _carrito_de(request)
    if request.method == 'POST':
        codigo = request.POST.get('codigo', '').strip()
        faltantes = campos_faltantes([('Código de descuento', codigo)])
        if faltantes:
            messages.error(request, mensaje_campos_faltantes(faltantes))
        elif Promocion.vigente_por_codigo(codigo):
            carrito.cupon_codigo = codigo
            carrito.save(update_fields=['cupon_codigo'])
            messages.success(request, 'Cupón aplicado correctamente.')
        else:
            messages.error(request, f'El código "{codigo}" no es válido o ya expiró.')
    destino = request.META.get('HTTP_REFERER')
    return redirect(destino) if destino else redirect('app_carrito:ver')


@rol_requerido('cliente')
def finalizar_compra(request):
    carrito = _carrito_de(request)

    if request.method != 'POST':
        return redirect('app_carrito:ver')

    metodo_pago = request.POST.get('metodo_pago', 'tarjeta')

    try:
        venta = carrito.registrar_venta(
            cliente=request.user,
            vendedor=None,
            metodo_montos=[(metodo_pago, carrito.total)],
        )
    except ValueError as error:
        messages.error(request, str(error))
        return redirect('app_carrito:ver')

    Notificacion.objects.create(
        usuario=request.user,
        titulo='Compra realizada',
        mensaje=f'Tu pedido #{venta.pk} por ${peso(venta.total)} fue registrado con éxito.',
        tipo='compra',
    )

    messages.success(request, 'Venta registrada exitosamente.')
    return redirect('app_ventas:comprobante', pk=venta.pk)
