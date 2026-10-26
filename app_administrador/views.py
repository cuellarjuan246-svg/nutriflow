from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db.models import Count, Sum
from django.shortcuts import redirect, render
from django.utils import timezone

from app_productos.models import Producto
from app_usuarios.decorators import rol_requerido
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

        if not nombre or not email or not password:
            messages.error(request, 'Nombre, correo y contraseña son obligatorios.')
        elif Usuario.objects.filter(email__iexact=email).exists():
            messages.error(request, 'Ya existe una cuenta con ese correo.')
        else:
            usuario = Usuario.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=nombre,
                rol=Usuario.ROL_VENDEDOR,
            )
            Vendedor.objects.create(usuario=usuario)
            messages.success(request, 'Vendedor registrado correctamente.')
        return redirect('app_administrador:vendedores')

    lista = Vendedor.objects.select_related('usuario').all()
    return render(request, TEMPLATE, {
        'vista': 'vendedores', 'vendedores': lista, 'seccion': 'vendedores',
    })
