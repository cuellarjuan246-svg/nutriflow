from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db.models import Count, Q, Sum
from django.shortcuts import redirect, render
from django.utils import timezone

from app_productos.models import Producto
from app_usuarios.decorators import rol_requerido
from app_usuarios.validaciones import campos_faltantes, mensaje_campos_faltantes
from app_ventas.models import DetalleVenta, Venta
from app_vendedor.models import Vendedor

from .models import Administrador

Usuario = get_user_model()

TEMPLATE = 'app_administrador/administrador.html'


@rol_requerido('administrador')
def dashboard(request):
    hoy = timezone.localdate()
    ventas_hoy = Venta.objects.filter(fecha__date=hoy, estado=Venta.ESTADO_COMPLETADA)

    resumen = ventas_hoy.aggregate(total=Sum('total'), pedidos=Count('id'))
    ingresos_hoy = resumen['total'] or 0
    pedidos_hoy = resumen['pedidos'] or 0

    mas_vendido = (
        DetalleVenta.objects.filter(venta__in=ventas_hoy)
        .values('nombre_producto')
        .annotate(unidades=Sum('cantidad'))
        .order_by('-unidades')
        .first()
    )

    stock_bajo = Producto.objects.filter(
        estado=True, stock__lte=Producto.UMBRAL_STOCK_BAJO
    ).count()

    ventas_recientes = (
        Venta.objects.select_related('cliente', 'vendedor')
        .order_by('-fecha')[:5]
    )

    contexto = {
        'vista': 'dashboard',
        'ingresos_hoy': ingresos_hoy,
        'pedidos_hoy': pedidos_hoy,
        'mas_vendido': mas_vendido,
        'stock_bajo': stock_bajo,
        'ventas_recientes': ventas_recientes,
        'seccion': 'dashboard',
    }
    return render(request, TEMPLATE, contexto)


@rol_requerido('administrador')
def vendedores(request):
    if request.method == 'POST':
        nombre = request.POST.get('nombre', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        telefono = request.POST.get('telefono', '').strip()
        direccion = request.POST.get('direccion', '').strip()

        faltantes = campos_faltantes([
            ('Nombre completo', nombre),
            ('Correo electrónico', email),
            ('Contraseña temporal', password),
            ('Teléfono', telefono),
            ('Dirección', direccion),
        ])

        if faltantes:
            messages.error(request, mensaje_campos_faltantes(faltantes))
        elif len(password) < 6:
            messages.error(request, 'La contraseña debe tener mínimo 6 caracteres.')
        elif Usuario.objects.filter(email__iexact=email).exists():
            messages.error(request, f'Ya existe una cuenta registrada con el correo "{email}".')
        else:
            Vendedor.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=nombre,
                telefono=telefono,
                direccion=direccion,
            )
            messages.success(request, 'Vendedor registrado correctamente.')
        return redirect('app_administrador:vendedores')

    lista = Vendedor.objects.all()
    return render(request, TEMPLATE, {
        'vista': 'vendedores', 'vendedores': lista, 'seccion': 'vendedores',
    })


@rol_requerido('administrador')
def venta_rapida(request):
    from app_carrito.models import Carrito
    from app_productos.views import con_promocion

    carrito, _creado = Carrito.objects.get_or_create(usuario=request.user)

    q = request.GET.get('q', '').strip()
    resultados = []
    if q:
        resultados = list(
            Producto.objects.filter(estado=True)
            .filter(Q(codigo_qr__iexact=q) | Q(nombre__icontains=q))[:5]
        )
        if not resultados:
            messages.error(request, f'No se encontró ningún producto activo para "{q}".')

    contexto = {
        'vista': 'venta_rapida',
        'carrito': carrito,
        'q': q,
        'items': con_promocion(resultados),
        'seccion': 'venta_rapida',
    }
    return render(request, TEMPLATE, contexto)


@rol_requerido('administrador')
def venta_rapida_cobrar(request):
    from app_carrito.models import Carrito

    carrito, _creado = Carrito.objects.get_or_create(usuario=request.user)

    if request.method != 'POST':
        return redirect('app_administrador:venta_rapida')

    metodo_pago = request.POST.get('metodo_pago', 'efectivo')

    try:
        venta = carrito.registrar_venta(
            cliente=None, vendedor=request.user, metodo_montos=[(metodo_pago, carrito.total)],
        )
    except ValueError as error:
        messages.error(request, str(error))
        return redirect('app_administrador:venta_rapida')

    messages.success(request, 'Venta registrada exitosamente.')
    return redirect('app_ventas:comprobante', pk=venta.pk)


@rol_requerido('administrador')
def ayuda(request):
    credenciales = request.user.administrador.credenciales_biometricas.all()
    return render(request, TEMPLATE, {
        'vista': 'ayuda', 'seccion': 'ayuda', 'credenciales_biometricas': credenciales,
    })
