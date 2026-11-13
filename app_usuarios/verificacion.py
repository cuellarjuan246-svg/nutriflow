import base64
import json
import re
import secrets
import urllib.error
import urllib.parse
import urllib.request
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.core.mail import send_mail
from django.utils import timezone

from .models import CodigoVerificacion

CORREO = CodigoVerificacion.CANAL_CORREO
SMS = CodigoVerificacion.CANAL_SMS


class ErrorEnvioCorreo(Exception):
    pass


class ErrorEnvioSMS(Exception):
    pass


# ---------------------------------------------------------------- teléfono

def normalizar_telefono(texto):
    """Devuelve el número en formato internacional (+573001234567) o None si no es válido.

    Acepta celulares colombianos (10 dígitos que empiezan por 3, con o sin +57)
    o cualquier número internacional escrito con + y el indicativo del país.
    """
    limpio = re.sub(r'[\s\-().]', '', texto or '')
    if re.fullmatch(r'3\d{9}', limpio):
        return '+57' + limpio
    if re.fullmatch(r'(\+?57)3\d{9}', limpio):
        return '+57' + limpio[-10:]
    if re.fullmatch(r'\+[1-9]\d{7,14}', limpio):
        return limpio
    return None


# ---------------------------------------------------------------- códigos

def _nuevo_codigo(usuario, canal):
    codigo = f'{secrets.randbelow(1_000_000):06d}'
    CodigoVerificacion.objects.update_or_create(
        usuario=usuario,
        canal=canal,
        defaults={'codigo_hash': make_password(codigo), 'intentos': 0, 'verificado': False},
    )
    return codigo


def enviar_codigo(usuario):
    """Genera un código nuevo de 6 dígitos y lo envía al correo del usuario."""
    codigo = _nuevo_codigo(usuario, CORREO)

    minutos = settings.CODIGO_VERIFICACION_MINUTOS
    nombre = usuario.first_name or usuario.email
    texto = (
        f'Hola {nombre},\n\n'
        f'Tu código para verificar tu cuenta de NutriFlow es: {codigo}\n\n'
        f'Vence en {minutos} minutos. Si no creaste esta cuenta, ignora este correo.'
    )
    html = (
        f'<div style="font-family:Arial,sans-serif;max-width:480px;margin:auto">'
        f'<h2 style="color:#7c3aed">NutriFlow</h2>'
        f'<p>Hola {nombre},</p>'
        f'<p>Tu código para verificar tu cuenta es:</p>'
        f'<p style="font-size:32px;font-weight:bold;letter-spacing:8px;color:#0f172a">{codigo}</p>'
        f'<p style="color:#64748b">Vence en {minutos} minutos. '
        f'Si no creaste esta cuenta, ignora este correo.</p></div>'
    )

    try:
        send_mail(
            'Tu código de verificación de NutriFlow',
            texto,
            None,
            [usuario.email],
            html_message=html,
        )
    except Exception as error:
        raise ErrorEnvioCorreo(str(error)) from error


# Códigos de error de Twilio que significan "ese número no sirve".
_ERRORES_TWILIO = {
    21211: 'El número de teléfono no es válido.',
    21614: 'El número no es un celular y no puede recibir SMS.',
    21408: 'No se pueden enviar SMS a ese país.',
    21610: 'Ese número bloqueó los mensajes de NutriFlow.',
    21608: 'La cuenta de prueba de Twilio solo envía SMS a números verificados en twilio.com.',
}


def enviar_codigo_sms(usuario):
    """Genera un código nuevo de 6 dígitos y lo envía por SMS al teléfono del usuario."""
    numero = normalizar_telefono(usuario.telefono)
    if not numero:
        raise ErrorEnvioSMS('El número de teléfono no es válido.')

    codigo = _nuevo_codigo(usuario, SMS)
    mensaje = (
        f'NutriFlow: tu código de verificación es {codigo}. '
        f'Vence en {settings.CODIGO_VERIFICACION_MINUTOS} minutos.'
    )

    sid = settings.TWILIO_ACCOUNT_SID
    token = settings.TWILIO_AUTH_TOKEN
    remitente = settings.TWILIO_NUMERO
    if not (sid and token and remitente):
        # Sin credenciales (desarrollo): el SMS se muestra en la consola del servidor.
        print(f'\n[SMS simulado] Para: {numero}\n{mensaje}\n', flush=True)
        return

    url = f'https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json'
    datos = urllib.parse.urlencode({'To': numero, 'From': remitente, 'Body': mensaje}).encode()
    peticion = urllib.request.Request(url, data=datos, method='POST')
    credencial = base64.b64encode(f'{sid}:{token}'.encode()).decode()
    peticion.add_header('Authorization', f'Basic {credencial}')

    try:
        with urllib.request.urlopen(peticion, timeout=15):
            pass
    except urllib.error.HTTPError as error:
        try:
            codigo_twilio = json.loads(error.read().decode()).get('code')
        except (ValueError, AttributeError):
            codigo_twilio = None
        motivo = _ERRORES_TWILIO.get(codigo_twilio, 'No pudimos enviar el SMS.')
        raise ErrorEnvioSMS(motivo) from error
    except Exception as error:
        raise ErrorEnvioSMS('No pudimos enviar el SMS. Intenta de nuevo en un momento.') from error


def verificar_codigo(usuario, codigo, canal=CORREO):
    """Revisa el código de un canal. Devuelve (True, '') si es correcto; (False, motivo) si no.

    La cuenta se activa cuando todos los canales requeridos quedaron verificados.
    """
    registro = CodigoVerificacion.objects.filter(usuario=usuario, canal=canal).first()
    if not registro:
        return False, 'No hay un código activo. Pide uno nuevo.'
    if registro.verificado:
        return True, ''

    vencimiento = registro.creado + timedelta(minutes=settings.CODIGO_VERIFICACION_MINUTOS)
    if timezone.now() > vencimiento:
        return False, 'El código venció. Pide uno nuevo.'

    if registro.intentos >= CodigoVerificacion.MAX_INTENTOS:
        return False, 'Demasiados intentos fallidos. Pide un código nuevo.'

    if not check_password(codigo, registro.codigo_hash):
        registro.intentos += 1
        registro.save(update_fields=['intentos'])
        restantes = CodigoVerificacion.MAX_INTENTOS - registro.intentos
        return False, f'El código no es correcto. Te quedan {restantes} intento(s).'

    registro.verificado = True
    registro.save(update_fields=['verificado'])
    activar_si_completo(usuario)
    return True, ''


def canales_verificados(usuario):
    return set(
        CodigoVerificacion.objects.filter(usuario=usuario, verificado=True)
        .values_list('canal', flat=True)
    )


def canales_requeridos():
    """Correo siempre; SMS solo si Twilio está configurado (settings.SMS_OBLIGATORIO)."""
    return {CORREO, SMS} if settings.SMS_OBLIGATORIO else {CORREO}


def activar_si_completo(usuario):
    """Activa la cuenta cuando todos los canales requeridos están verificados. Devuelve True si quedó activa."""
    if canales_requeridos() <= canales_verificados(usuario):
        CodigoVerificacion.objects.filter(usuario=usuario).delete()
        usuario.is_active = True
        usuario.save(update_fields=['is_active'])
        return True
    return False
