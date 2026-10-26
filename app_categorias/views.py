from django.contrib import messages
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from app_usuarios.decorators import rol_requerido

from .models import Categoria


@rol_requerido('administrador')
def lista(request):
    if request.method == 'POST':
        nombre = request.POST.get('nombre', '').strip()
        color = request.POST.get('color', '#2563eb').strip()
        if nombre:
            Categoria.objects.create(nombre=nombre, color=color)
            messages.success(request, 'Categoría creada correctamente.')
        else:
            messages.error(request, 'El nombre de la categoría es obligatorio.')
        return redirect('app_categorias:lista')

    categorias = Categoria.objects.annotate(total_productos=Count('productos'))

    return render(request, 'app_categorias/categorias.html', {
        'categorias': categorias, 'seccion': 'categorias',
    })


@rol_requerido('administrador')
def editar(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        categoria.nombre = request.POST.get('nombre', categoria.nombre).strip()
        categoria.color = request.POST.get('color', categoria.color).strip()
        categoria.save()
        messages.success(request, 'Categoría actualizada.')
    return redirect('app_categorias:lista')


@rol_requerido('administrador')
def eliminar(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        categoria.delete()
        messages.success(request, 'Categoría eliminada.')
    return redirect('app_categorias:lista')
