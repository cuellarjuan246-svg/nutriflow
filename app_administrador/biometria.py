"""
Autenticación biométrica (WebAuthn) para administradores: permite registrar
una llave de acceso (huella, rostro o PIN del sistema operativo) y usarla
para iniciar sesión sin escribir la contraseña.
"""
import base64
import json

import webauthn
from django.contrib.auth import login
from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST
from webauthn.helpers.structs import (
    AuthenticatorSelectionCriteria,
    ResidentKeyRequirement,
    UserVerificationRequirement,
)

from app_usuarios.decorators import rol_requerido

from .models import CredencialBiometrica

RP_NAME = 'NutriFlow'


def _rp_id(request):
    return request.get_host().split(':')[0]


def _origin(request):
    return f'{request.scheme}://{request.get_host()}'


@rol_requerido('administrador')
@require_GET
def registro_opciones(request):
    admin = request.user.administrador
    opciones = webauthn.generate_registration_options(
        rp_id=_rp_id(request),
        rp_name=RP_NAME,
        user_id=str(admin.pk).encode(),
        user_name=admin.email,
        user_display_name=admin.get_full_name() or admin.username,
        authenticator_selection=AuthenticatorSelectionCriteria(
            resident_key=ResidentKeyRequirement.PREFERRED,
            user_verification=UserVerificationRequirement.PREFERRED,
        ),
    )
    request.session['biometria_registro_challenge'] = base64.b64encode(opciones.challenge).decode()
    return JsonResponse(json.loads(webauthn.options_to_json(opciones)))


@rol_requerido('administrador')
@require_POST
def registro_verificar(request):
    admin = request.user.administrador
    challenge_b64 = request.session.pop('biometria_registro_challenge', None)
    if not challenge_b64:
        return JsonResponse({'error': 'No hay un registro en curso. Vuelve a intentarlo.'}, status=400)

    try:
        verificacion = webauthn.verify_registration_response(
            credential=request.body.decode(),
            expected_challenge=base64.b64decode(challenge_b64),
            expected_rp_id=_rp_id(request),
            expected_origin=_origin(request),
        )
    except Exception as error:
        return JsonResponse({'error': f'No se pudo verificar: {error}'}, status=400)

    credential_id = base64.urlsafe_b64encode(verificacion.credential_id).decode().rstrip('=')
    if CredencialBiometrica.objects.filter(credential_id=credential_id).exists():
        return JsonResponse({'error': 'Esa llave ya está registrada.'}, status=400)

    CredencialBiometrica.objects.create(
        administrador=admin,
        credential_id=credential_id,
        public_key=base64.b64encode(verificacion.credential_public_key).decode(),
        sign_count=verificacion.sign_count,
    )
    admin.autenticacion_biometrica = True
    admin.save(update_fields=['autenticacion_biometrica'])
    return JsonResponse({'ok': True})


@rol_requerido('administrador')
@require_POST
def credencial_eliminar(request, pk):
    CredencialBiometrica.objects.filter(pk=pk, administrador=request.user.administrador).delete()
    if not CredencialBiometrica.objects.filter(administrador=request.user.administrador).exists():
        admin = request.user.administrador
        admin.autenticacion_biometrica = False
        admin.save(update_fields=['autenticacion_biometrica'])
    return JsonResponse({'ok': True})


@require_GET
def login_opciones(request):
    opciones = webauthn.generate_authentication_options(
        rp_id=_rp_id(request),
        user_verification=UserVerificationRequirement.PREFERRED,
    )
    request.session['biometria_login_challenge'] = base64.b64encode(opciones.challenge).decode()
    return JsonResponse(json.loads(webauthn.options_to_json(opciones)))


@require_POST
def login_verificar(request):
    challenge_b64 = request.session.pop('biometria_login_challenge', None)
    if not challenge_b64:
        return JsonResponse({'error': 'La sesión de acceso expiró. Vuelve a intentarlo.'}, status=400)

    cuerpo = request.body.decode()
    try:
        payload = json.loads(cuerpo)
        credencial = CredencialBiometrica.objects.select_related(
            'administrador'
        ).get(credential_id=payload.get('id'))
    except (ValueError, CredencialBiometrica.DoesNotExist):
        return JsonResponse({'error': 'No reconocemos esa llave en este sistema.'}, status=400)

    try:
        verificacion = webauthn.verify_authentication_response(
            credential=cuerpo,
            expected_challenge=base64.b64decode(challenge_b64),
            expected_rp_id=_rp_id(request),
            expected_origin=_origin(request),
            credential_public_key=base64.b64decode(credencial.public_key),
            credential_current_sign_count=credencial.sign_count,
        )
    except Exception as error:
        return JsonResponse({'error': f'No se pudo verificar: {error}'}, status=400)

    credencial.sign_count = verificacion.new_sign_count
    credencial.save(update_fields=['sign_count'])

    admin = credencial.administrador
    login(request, admin, backend='django.contrib.auth.backends.ModelBackend')
    return JsonResponse({'ok': True, 'redirect': '/app_administrador/'})
