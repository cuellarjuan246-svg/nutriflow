from django.contrib import messages
from django.db.models import Avg, Q
from django.shortcuts import get_object_or_404, redirect, render

from app_categorias.models import Categoria
from app_usuarios.decorators import rol_requerido
from app_usuarios.validaciones import campos_faltantes, mensaje_campos_faltantes

from .models import Producto

TEMPLATE = 'app_productos/productos.html'


def con_promocion(productos):
    from app_promociones.models import Promocion

    resultado = []
    for producto in productos:
        promo = Promocion.vigente_para(producto)
        precio_final = promo.aplicar_descuento(producto.precio) if promo else producto.precio
        resultado.append({
            'producto': producto,
            'promocion': promo,
            'precio_final': precio_final,
        })
    return resultado


def catalogo(request):
    productos = (
        Producto.objects.filter(estado=True)
        .select_related('categoria')
        .annotate(rating=Avg('resena__calificacion'))
    )

    q = request.GET.get('q', '').strip()
    categoria_id = request.GET.get('categoria', '')
    objetivo = request.GET.get('objetivo', '')

    if q:
        productos = productos.filter(
            Q(nombre__icontains=q)
            | Q(codigo_qr__icontains=q)
            | Q(categoria__nombre__icontains=q)
        )
    if categoria_id:
        productos = productos.filter(categoria_id=categoria_id)
    if objetivo:
        productos = productos.filter(objetivo=objetivo)

    contexto = {
        'vista': 'catalogo',
        'base_template': 'base_tienda.html',
        'items': con_promocion(productos),
        'categorias': Categoria.objects.all(),
        'objetivos': Producto.objects.exclude(objetivo='').values_list(
            'objetivo', flat=True
        ).distinct(),
        'q': q,
        'categoria_id': str(categoria_id),
        'objetivo': objetivo,
        'seccion': 'catalogo',
    }
    return render(request, TEMPLATE, contexto)


def detalle(request, pk):
    producto = get_object_or_404(Producto, pk=pk, estado=True)
    item = con_promocion([producto])[0]
    resenas = producto.resena_set.select_related('cliente').all()
    return render(request, TEMPLATE, {
        'vista': 'detalle',
        'base_template': 'base_tienda.html',
        'item': item,
        'resenas': resenas,
        'seccion': 'catalogo',
    })


@rol_requerido('administrador')
def lista_admin(request):
    from app_promociones.models import Promocion

    queryset = Producto.objects.select_related('categoria').all()
    q = request.GET.get('q', '').strip()
    if q:
        queryset = queryset.filter(
            Q(nombre__icontains=q) | Q(codigo_qr__icontains=q) | Q(categoria__nombre__icontains=q)
        )
    productos = list(queryset)
    promos = {
        p.producto_id: p
        for p in Promocion.objects.filter(producto__in=productos, activa=True)
    }
    for producto in productos:
        producto.promocion_actual = promos.get(producto.id)

    return render(request, TEMPLATE, {
        'vista': 'lista_admin',
        'base_template': 'base_admin.html',
        'productos': productos,
        'seccion': 'productos',
        'q': q,
    })


@rol_requerido('administrador')
def guardar(request, pk=None):
    from app_promociones.models import Promocion

    producto = get_object_or_404(Producto, pk=pk) if pk else Producto()
    promo_actual = Promocion.objects.filter(producto=producto, activa=True).first() if pk else None

    contexto_base = {
        'vista': 'form',
        'base_template': 'base_admin.html',
        'producto': producto,
        'categorias': Categoria.objects.all(),
        'promo_actual': promo_actual,
        'seccion': 'productos',
    }

    if request.method == 'POST':
        nombre = request.POST.get('nombre', '').strip()
        categoria_id = request.POST.get('categoria') or ''
        descripcion = request.POST.get('descripcion', '').strip()
        precio = request.POST.get('precio', '').strip()
        stock = request.POST.get('stock', '').strip()
        objetivo = request.POST.get('objetivo', '').strip()
        modo_uso = request.POST.get('modo_uso', '').strip()
        ingredientes = request.POST.get('ingredientes', '').strip()
        imagen = request.POST.get('imagen', '').strip()
        codigo_qr = request.POST.get('codigo_qr', '').strip()

        faltantes = campos_faltantes([
            ('Nombre del Producto', nombre),
            ('Precio', precio),
            ('Stock', stock),
            ('Categoría', categoria_id),
            ('Descripción', descripcion),
        ])

        if faltantes:
            messages.error(request, mensaje_campos_faltantes(faltantes))
            producto.nombre = nombre
            producto.descripcion = descripcion
            producto.objetivo = objetivo
            producto.modo_uso = modo_uso
            producto.ingredientes = ingredientes
            producto.imagen = imagen
            producto.codigo_qr = codigo_qr
            return render(request, TEMPLATE, contexto_base)

        producto.nombre = nombre
        producto.categoria_id = categoria_id
        producto.descripcion = descripcion
        producto.objetivo = objetivo
        producto.modo_uso = modo_uso
        producto.ingredientes = ingredientes
        producto.imagen = imagen
        producto.codigo_qr = codigo_qr
        producto.estado = bool(request.POST.get('estado'))

        try:
            producto.precio = precio
            producto.stock = stock
        except (TypeError, ValueError):
            messages.error(request, 'Precio y stock deben ser numéricos.')
            return render(request, TEMPLATE, contexto_base)

        producto.save()

        if request.POST.get('agregar_descuento'):
            Promocion.objects.update_or_create(
                producto=producto,
                defaults=dict(
                    porcentaje_descuento=request.POST.get('descuento_porcentaje', 10),
                    fecha_inicio=request.POST.get('descuento_inicio') or None,
                    fecha_fin=request.POST.get('descuento_fin') or None,
                    activa=True,
                )
            )
        elif promo_actual:
            promo_actual.desactivar()

        messages.success(request, 'Producto guardado correctamente.')
        return redirect('app_productos:lista_admin')

    return render(request, TEMPLATE, contexto_base)


@rol_requerido('administrador')
def activar_desactivar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        if producto.estado:
            producto.desactivar()
        else:
            producto.activar()
    return redirect('app_productos:lista_admin')


@rol_requerido('administrador')
def eliminar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        producto.delete()
        messages.success(request, 'Producto eliminado.')
    return redirect('app_productos:lista_admin')
