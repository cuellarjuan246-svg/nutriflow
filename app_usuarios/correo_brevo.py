"""Backend de correo que envía por la API HTTPS de Brevo (brevo.com).

Se usa en el host porque el plan gratis de Render bloquea los puertos SMTP (587/465),
así que Gmail por SMTP no funciona allá. Brevo es gratis hasta 300 correos al día.
"""
import json
import urllib.error
import urllib.request
from email.utils import parseaddr

from django.core.mail.backends.base import BaseEmailBackend

URL_API = 'https://api.brevo.com/v3/smtp/email'


class BrevoBackend(BaseEmailBackend):
    def __init__(self, *, api_key, timeout=15, **kwargs):
        super().__init__(**kwargs)
        self.api_key = api_key
        self.timeout = timeout

    def send_messages(self, email_messages):
        enviados = 0
        for mensaje in email_messages:
            self._enviar(mensaje)
            enviados += 1
        return enviados

    def _enviar(self, mensaje):
        nombre, correo = parseaddr(str(mensaje.from_email))
        cuerpo = {
            'sender': {'name': nombre or 'NutriFlow', 'email': correo},
            'to': [{'email': parseaddr(str(d))[1]} for d in mensaje.to],
            'subject': str(mensaje.subject),
            'textContent': mensaje.body,
        }
        for contenido, tipo in getattr(mensaje, 'alternatives', []):
            if tipo == 'text/html':
                cuerpo['htmlContent'] = contenido

        peticion = urllib.request.Request(
            URL_API, data=json.dumps(cuerpo).encode(), method='POST',
            headers={
                'api-key': self.api_key,
                'Content-Type': 'application/json',
                'Accept': 'application/json',
            },
        )
        try:
            with urllib.request.urlopen(peticion, timeout=self.timeout):
                pass
        except urllib.error.HTTPError as error:
            detalle = error.read().decode(errors='ignore')
            raise RuntimeError(f'Brevo rechazó el correo ({error.code}): {detalle}') from error
