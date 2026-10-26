from django.conf import settings
from django.db import models


class Administrador(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='administrador'
    )
    autenticacion_biometrica = models.BooleanField(default=False)

    def __str__(self):
        return self.usuario.get_full_name() or self.usuario.username
