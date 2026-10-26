from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from app_productos.models import Producto
from app_usuarios.decorators import rol_requerido

from .models import Cliente, Resena

Usuario = get_user_model()

TEMPLATE = 'app_clientes/clientes.html'


def registro(request):
    if request.user.is_authenticated:
        return redirect('app_productos:catalogo')

    datos = {}
    if request.method == 'POST':
        datos = {
            'nombre': request.POST.get('nombre', '').strip(),
            'email': request.POST.get('email', '').strip(),
            'password': request.POST.get('password', ''),
            'telefono': request.POST.get('telefono', '').strip(),
            'direccion': request.POST.get('direccion', '').strip(),
        }

        error = None
        if not datos['nombre'] or not datos['email'] or not datos['password']:
            error = 'Nombre, correo y contraseña son obligatorios.'
        elif len(datos['password']) < 6:
            error = 'La contraseña debe tener mínimo 6 caracteres.'
        elif Usuario.objects.filter(email__iexact=datos['email']).exists():
            error = 'Ya existe una cuenta registrada con ese correo.'

        if error:
            messages.error(request, error)
        else:
            with transaction.atomic():
                usuario = Usuario.objects.create_user(
                    username=datos['email'],
                    email=datos['email'],
                    password=datos['password'],
                    first_name=datos['nombre'],
                    telefono=datos['telefono'],
                    direccion=datos['direccion'],
                    rol=Usuario.ROL_CLIENTE,
                )
                Cliente.objects.create(usuario=usuario)
            messages.success(request, '¡Cuenta creada! Ahora puedes iniciar sesión.')
            return redirect('app_usuarios:login')

    return render(request, TEMPLATE, {
        'vista': 'registro', 'base_template': 'base.html', 'datos': datos,
    })


@rol_requerido('cliente')
def perfil(request):
    usuario = request.user
    if request.method == 'POST':
        usuario.first_name = request.POST.get('nombre', usuario.first_name).strip()
        usuario.telefono = request.POST.get('telefono', usuario.telefono).strip()
        usuario.direccion = request.POST.get('direccion', usuario.direccion).strip()
        usuario.save()
        messages.success(request, 'Perfil actualizado.')
        return redirect('app_clientes:perfil')

    return render(request, TEMPLATE, {
        'vista': 'perfil', 'base_template': 'base_tienda.html', 'seccion': 'perfil',
    })


@rol_requerido('cliente')
def calificar(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)
    cliente = get_object_or_404(Cliente, usuario=request.user)
    if request.method == 'POST':
        Resena.objects.create(
            producto=producto,
            cliente=cliente,
            calificacion=request.POST.get('calificacion', 5),
            comentario=request.POST.get('comentario', '').strip(),
        )
        messages.success(request, 'Gracias por tu reseña.')
    return redirect('app_productos:detalle', pk=producto.pk)
