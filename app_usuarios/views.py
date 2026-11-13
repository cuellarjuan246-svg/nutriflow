from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import Notificacion
from .validaciones import campos_faltantes, mensaje_campos_faltantes

Usuario = get_user_model()

TEMPLATE = 'app_usuarios/usuarios.html'


def _url_por_rol(rol):
    if rol == Usuario.ROL_VENDEDOR:
        return reverse('app_vendedor:punto_de_venta')
    if rol == Usuario.ROL_ADMINISTRADOR:
        return reverse('app_administrador:dashboard')
    return reverse('app_productos:catalogo')


def _base_de(usuario):
    if usuario.rol == Usuario.ROL_ADMINISTRADOR:
        return 'base_admin.html'
    if usuario.rol == Usuario.ROL_VENDEDOR:
        return 'base_pos.html'
    return 'base_tienda.html'


def Registrar(request):
    rol = request.POST.get('rol') or request.GET.get('rol') or Usuario.ROL_CLIENTE
    if rol not in dict(Usuario.ROLES):
        rol = Usuario.ROL_CLIENTE

    if request.user.is_authenticated:
        return redirect(_url_por_rol(request.user.rol))

    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        faltantes = campos_faltantes([
            ('Correo electrónico', email),
            ('Contraseña', password),
        ])
        if faltantes:
            messages.error(request, mensaje_campos_faltantes(faltantes))
        else:
            usuario_obj = Usuario.objects.filter(email__iexact=email).first()
            usuario = None

            if usuario_obj and not usuario_obj.is_active and usuario_obj.check_password(password):
                request.session['verificar_email'] = usuario_obj.email
                messages.error(
                    request,
                    'Tu cuenta todavía no está verificada. Escribe los códigos que te enviamos.'
                )
                return redirect('app_clientes:verificar')

            if usuario_obj:
                usuario = authenticate(
                    request,
                    username=usuario_obj.username,
                    password=password
                )

            if usuario is not None and usuario.rol == rol:
                login(request, usuario)
                return redirect(_url_por_rol(usuario.rol))

            if rol == Usuario.ROL_ADMINISTRADOR:
                messages.error(request, 'Credenciales de administrador inválidas')
            elif rol == Usuario.ROL_VENDEDOR:
                messages.error(
                    request,
                    'Credenciales de vendedor inválidas. '
                    'Solo personal autorizado puede acceder.'
                )
            else:
                messages.error(request, 'Credenciales de cliente inválidas')

    return render(request, TEMPLATE, {
        'vista': 'login', 'base_template': 'base.html', 'rol': rol,
    })


@require_POST
def logout_view(request):
    logout(request)
    return redirect('app_usuarios:login')


@login_required
def notificaciones(request):
    lista = request.user.notificaciones.all()
    return render(request, TEMPLATE, {
        'vista': 'notificaciones',
        'base_template': _base_de(request.user),
        'notificaciones': lista,
    })


@login_required
def marcar_leida(request, pk):
    notificacion = get_object_or_404(Notificacion, pk=pk, usuario=request.user)
    if request.method == 'POST':
        notificacion.marcar_leida()
    return redirect('app_usuarios:notificaciones')
