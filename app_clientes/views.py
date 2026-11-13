from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from app_productos.models import Producto
from app_usuarios.decorators import rol_requerido
from app_usuarios.models import CodigoVerificacion
from app_usuarios.validaciones import campos_faltantes, mensaje_campos_faltantes
from app_usuarios.verificacion import (
    CORREO, SMS, ErrorEnvioCorreo, ErrorEnvioSMS, canales_verificados, enviar_codigo,
    enviar_codigo_sms, normalizar_telefono, verificar_codigo,
)

from .models import Cliente, Resena

Usuario = get_user_model()

TEMPLATE = 'app_clientes/clientes.html'

SEGUNDOS_ENTRE_REENVIOS = 60


def _correo_valido(email):
    try:
        validate_email(email)
        return True
    except ValidationError:
        return False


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

        faltantes = campos_faltantes([
            ('Nombre completo', datos['nombre']),
            ('Correo electrónico', datos['email']),
            ('Contraseña', datos['password']),
            ('Teléfono', datos['telefono']),
            ('Dirección', datos['direccion']),
        ])

        existente = Usuario.objects.filter(email__iexact=datos['email']).first()
        telefono = normalizar_telefono(datos['telefono'])

        error = None
        if faltantes:
            error = mensaje_campos_faltantes(faltantes)
        elif not _correo_valido(datos['email']):
            error = f'El correo "{datos["email"]}" no es válido. Revisa que esté bien escrito.'
        elif not telefono:
            error = (
                f'El número "{datos["telefono"]}" no es válido. Escribe un celular de 10 dígitos '
                '(ej. 3001234567) o un número internacional con + y el indicativo.'
            )
        elif len(datos['password']) < 6:
            error = 'La contraseña debe tener mínimo 6 caracteres.'
        elif existente and (existente.is_active or existente.last_login):
            error = f'Ya existe una cuenta registrada con el correo "{datos["email"]}".'

        if error:
            messages.error(request, error)
        else:
            # Un registro anterior que nunca verificó el correo no bloquea al dueño real.
            if existente:
                existente.delete()

            with transaction.atomic():
                cliente = Cliente.objects.create_user(
                    username=datos['email'],
                    email=datos['email'],
                    password=datos['password'],
                    first_name=datos['nombre'],
                    # Los celulares colombianos se guardan con 10 dígitos; los demás con +indicativo.
                    telefono=telefono[3:] if telefono.startswith('+57') else telefono,
                    direccion=datos['direccion'],
                    is_active=False,
                )

            try:
                enviar_codigo(cliente)
                if settings.SMS_OBLIGATORIO:
                    enviar_codigo_sms(cliente)
            except ErrorEnvioCorreo:
                cliente.delete()
                messages.error(
                    request,
                    f'No pudimos enviar el código a "{datos["email"]}". '
                    'Revisa que el correo exista y esté bien escrito.'
                )
            except ErrorEnvioSMS as error:
                cliente.delete()
                messages.error(
                    request,
                    f'No pudimos enviar el SMS al número "{datos["telefono"]}". {error} '
                    'Revisa que el número exista y esté bien escrito.'
                )
            else:
                request.session['verificar_email'] = cliente.email
                if settings.SMS_OBLIGATORIO:
                    aviso = f'Te enviamos un código a {cliente.email} y otro por SMS a {cliente.telefono}.'
                else:
                    aviso = f'Te enviamos un código de 6 dígitos a {cliente.email}.'
                messages.success(request, aviso)
                return redirect('app_clientes:verificar')

    return render(request, TEMPLATE, {
        'vista': 'registro', 'base_template': 'base.html', 'datos': datos,
    })


def verificar(request):
    email = request.session.get('verificar_email')
    usuario = Usuario.objects.filter(email__iexact=email, is_active=False).first() if email else None
    if not usuario:
        messages.error(request, 'No hay ninguna cuenta pendiente de verificar.')
        return redirect('app_usuarios:login')

    if request.method == 'POST':
        canal = request.POST.get('canal')
        if canal not in (CORREO, SMS) or (canal == SMS and not settings.SMS_OBLIGATORIO):
            canal = CORREO
        destino = usuario.email if canal == CORREO else usuario.telefono
        nombre_codigo = 'Código del correo' if canal == CORREO else 'Código del SMS'

        if request.POST.get('accion') == 'reenviar':
            registro = CodigoVerificacion.objects.filter(usuario=usuario, canal=canal).first()
            espera = SEGUNDOS_ENTRE_REENVIOS
            if registro and registro.verificado:
                messages.success(request, f'{destino} ya está verificado.')
            elif registro and timezone.now() < registro.creado + timedelta(seconds=espera):
                messages.error(request, f'Espera {espera} segundos antes de pedir otro código.')
            else:
                try:
                    if canal == CORREO:
                        enviar_codigo(usuario)
                    else:
                        enviar_codigo_sms(usuario)
                    messages.success(request, f'Te enviamos un código nuevo a {destino}.')
                except (ErrorEnvioCorreo, ErrorEnvioSMS):
                    messages.error(request, 'No pudimos enviar el código. Intenta de nuevo en un momento.')
            return redirect('app_clientes:verificar')

        codigo = request.POST.get('codigo', '').strip()
        faltantes = campos_faltantes([(nombre_codigo, codigo)])
        if faltantes:
            messages.error(request, mensaje_campos_faltantes(faltantes))
        else:
            ok, motivo = verificar_codigo(usuario, codigo, canal)
            if not ok:
                messages.error(request, motivo)
            else:
                usuario.refresh_from_db(fields=['is_active'])
                if usuario.is_active:
                    request.session.pop('verificar_email', None)
                    messages.success(
                        request,
                        '¡Correo y teléfono verificados! Ya puedes iniciar sesión.' if settings.SMS_OBLIGATORIO
                        else '¡Correo verificado! Ya puedes iniciar sesión.'
                    )
                    return redirect(f"{reverse('app_usuarios:login')}?rol=cliente")
                falta = 'el código del SMS' if canal == CORREO else 'el código del correo'
                messages.success(request, f'¡{destino} verificado! Ahora escribe {falta}.')
        return redirect('app_clientes:verificar')

    verificados = canales_verificados(usuario)
    return render(request, TEMPLATE, {
        'vista': 'verificar', 'base_template': 'base.html',
        'email': usuario.email, 'telefono': usuario.telefono,
        'correo_ok': CORREO in verificados, 'sms_ok': SMS in verificados,
        'sms_requerido': settings.SMS_OBLIGATORIO,
    })


@rol_requerido('cliente')
def perfil(request):
    usuario = request.user
    if request.method == 'POST':
        nombre = request.POST.get('nombre', '').strip()
        telefono = request.POST.get('telefono', '').strip()
        direccion = request.POST.get('direccion', '').strip()

        faltantes = campos_faltantes([
            ('Nombre completo', nombre),
            ('Teléfono', telefono),
            ('Dirección', direccion),
        ])
        if faltantes:
            messages.error(request, mensaje_campos_faltantes(faltantes))
        elif not normalizar_telefono(telefono):
            messages.error(
                request,
                f'El número "{telefono}" no es válido. Escribe un celular de 10 dígitos (ej. 3001234567).'
            )
        else:
            usuario.first_name = nombre
            usuario.telefono = telefono
            usuario.direccion = direccion
            usuario.save()
            messages.success(request, 'Perfil actualizado.')
        return redirect('app_clientes:perfil')

    return render(request, TEMPLATE, {
        'vista': 'perfil', 'base_template': 'base_tienda.html', 'seccion': 'perfil',
    })


@rol_requerido('cliente')
def calificar(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)
    cliente = get_object_or_404(Cliente, pk=request.user.pk)
    if request.method == 'POST':
        comentario = request.POST.get('comentario', '').strip()
        calificacion = request.POST.get('calificacion', '').strip()

        faltantes = campos_faltantes([
            ('Calificación', calificacion),
        ])
        if faltantes:
            messages.error(request, mensaje_campos_faltantes(faltantes))
        else:
            Resena.objects.create(
                producto=producto,
                cliente=cliente,
                calificacion=calificacion,
                comentario=comentario,
            )
            messages.success(request, 'Gracias por tu reseña.')
    return redirect('app_productos:detalle', pk=producto.pk)
