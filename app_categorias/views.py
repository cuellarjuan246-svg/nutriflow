from django.contrib import messages
from django.db.models import Count
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from app_usuarios.decorators import rol_requerido
from app_usuarios.validaciones import campos_faltantes, mensaje_campos_faltantes

from .models import Categoria


@rol_requerido('administrador')
def lista(request):
    if request.method == 'POST':
        nombre = request.POST.get('nombre', '').strip()
        color = request.POST.get('color', '').strip()

        faltantes = campos_faltantes([
            ('Nombre', nombre),
            ('Color', color),
        ])
        if faltantes:
            messages.error(request, mensaje_campos_faltantes(faltantes))
        elif Categoria.objects.filter(nombre__iexact=nombre).exists():
            messages.error(request, f'Ya existe una categoría llamada "{nombre}".')
        else:
            Categoria.objects.create(nombre=nombre, color=color)
            messages.success(request, 'Categoría creada correctamente.')
        return redirect('app_categorias:lista')

    categorias = Categoria.objects.annotate(total_productos=Count('productos'))

    return render(request, 'app_categorias/categorias.html', {
        'vista': 'lista',
        'categorias': categorias, 'seccion': 'categorias',
    })


@rol_requerido('administrador')
def detalle(request, pk):
    """Consultar una categoría por su id, junto con sus productos."""
    categoria = get_object_or_404(Categoria, pk=pk)
    productos = categoria.productos.all()
    return render(request, 'app_categorias/categorias.html', {
        'vista': 'detalle',
        'categoria': categoria,
        'productos': productos,
        'seccion': 'categorias',
    })


@rol_requerido('administrador')
def editar(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        nombre = request.POST.get('nombre', '').strip()
        color = request.POST.get('color', '').strip()

        faltantes = campos_faltantes([
            ('Nombre', nombre),
            ('Color', color),
        ])
        if faltantes:
            messages.error(request, mensaje_campos_faltantes(faltantes))
        elif Categoria.objects.filter(nombre__iexact=nombre).exclude(pk=categoria.pk).exists():
            messages.error(request, f'Ya existe una categoría llamada "{nombre}".')
        else:
            categoria.nombre = nombre
            categoria.color = color
            categoria.save()
            messages.success(request, 'Categoría actualizada.')
    return redirect('app_categorias:lista')


@rol_requerido('administrador')
def eliminar(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        try:
            categoria.delete()
            messages.success(request, 'Categoría eliminada.')
        except ProtectedError:
            messages.error(
                request,
                f'No se puede eliminar "{categoria.nombre}" porque tiene productos asociados. '
                'Reasigna o elimina esos productos primero.'
            )
    return redirect('app_categorias:lista')
