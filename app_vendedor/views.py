from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db.models import Count, Sum
from django.shortcuts import redirect, render
from django.utils import timezone

from app_carrito.models import Carrito
from app_productos.models import Producto
from app_productos.templatetags.nutriflow_extras import peso
from app_productos.views import con_promocion
from app_usuarios.decorators import rol_requerido
from app_usuarios.models import Notificacion
from app_ventas.models import Venta

Usuario = get_user_model()


def _carrito_de(request):
    carrito, _creado = Carrito.objects.get_or_create(usuario=request.user)
    return carrito


@rol_requerido('vendedor')
def punto_de_venta(request):
    productos = Producto.objects.filter(estado=True).select_related('categoria')
    q = request.GET.get('q', '').strip()
    if q:
        from django.db.models import Q as DQ
        productos = productos.filter(DQ(nombre__icontains=q) | DQ(codigo_qr__icontains=q))

    carrito = _carrito_de(request)

    cliente_id = request.session.get('pos_cliente_id')
    cliente_seleccionado = Usuario.objects.filter(pk=cliente_id, rol='cliente').first() if cliente_id else None

    hoy = timezone.localdate()
    resumen = Venta.objects.filter(
        vendedor=request.user, fecha__date=hoy, estado=Venta.ESTADO_COMPLETADA
    ).aggregate(cantidad=Count('id'), total=Sum('total'))
    cantidad_hoy = resumen['cantidad'] or 0
    total_hoy = resumen['total'] or 0
    promedio_hoy = (total_hoy / cantidad_hoy) if cantidad_hoy else 0

    contexto = {
        'items': con_promocion(productos),
        'carrito': carrito,
        'cliente_seleccionado': cliente_seleccionado,
        'clientes': Usuario.objects.filter(rol='cliente').order_by('first_name'),
        'cantidad_hoy': cantidad_hoy,
        'total_hoy': total_hoy,
        'promedio_hoy': promedio_hoy,
        'q': q,
    }
    return render(request, 'app_vendedor/vendedor.html', contexto)


@rol_requerido('vendedor')
def seleccionar_cliente(request):
    if request.method == 'POST':
        cliente_id = request.POST.get('cliente_id')
        if cliente_id:
            request.session['pos_cliente_id'] = int(cliente_id)
        else:
            request.session.pop('pos_cliente_id', None)
    return redirect('app_vendedor:punto_de_venta')


@rol_requerido('vendedor')
def finalizar_venta(request):
    carrito = _carrito_de(request)

    if request.method != 'POST':
        return redirect('app_vendedor:punto_de_venta')

    cliente_id = request.session.get('pos_cliente_id')
    cliente = Usuario.objects.filter(pk=cliente_id, rol='cliente').first() if cliente_id else None

    if request.POST.get('combinado') == 'on':
        metodo_montos = []
        for indice in (1, 2):
            metodo = request.POST.get(f'metodo_{indice}')
            monto_texto = request.POST.get(f'monto_{indice}', '').strip()
            if metodo and monto_texto:
                try:
                    metodo_montos.append((metodo, Decimal(monto_texto)))
                except InvalidOperation:
                    pass

        suma = sum((monto for _metodo, monto in metodo_montos), Decimal('0'))
        if not metodo_montos or suma != carrito.total:
            messages.error(request, 'Los montos no suman el total de la venta.')
            return redirect('app_vendedor:punto_de_venta')
    else:
        metodo_pago = request.POST.get('metodo_pago', 'efectivo')
        metodo_montos = [(metodo_pago, carrito.total)]

    try:
        venta = carrito.registrar_venta(
            cliente=cliente, vendedor=request.user, metodo_montos=metodo_montos
        )
    except ValueError as error:
        messages.error(request, str(error))
        return redirect('app_vendedor:punto_de_venta')

    if cliente:
        Notificacion.objects.create(
            usuario=cliente,
            titulo='Compra realizada',
            mensaje=f'Tu pedido #{venta.pk} por ${peso(venta.total)} fue registrado con éxito.',
            tipo='compra',
        )
    request.session.pop('pos_cliente_id', None)

    messages.success(request, 'Venta registrada exitosamente.')
    return redirect('app_ventas:comprobante', pk=venta.pk)
