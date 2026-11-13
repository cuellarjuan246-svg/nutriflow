from django.contrib.auth.models import UserManager
from django.db import models

from app_usuarios.models import Usuario


class Administrador(Usuario):
    """Especialización de Usuario (herencia real de Django) para el rol administrador."""

    objects = UserManager()

    autenticacion_biometrica = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'administrador'
        verbose_name_plural = 'administradores'

    def save(self, *args, **kwargs):
        self.rol = Usuario.ROL_ADMINISTRADOR
        super().save(*args, **kwargs)


class CredencialBiometrica(models.Model):
    """
    Una llave de acceso (passkey) WebAuthn registrada por un administrador
    en un dispositivo (huella, rostro o PIN del sistema operativo).
    """
    administrador = models.ForeignKey(
        Administrador, on_delete=models.CASCADE, related_name='credenciales_biometricas'
    )
    credential_id = models.CharField(max_length=255, unique=True)
    public_key = models.TextField()
    sign_count = models.PositiveIntegerField(default=0)
    nombre_dispositivo = models.CharField(max_length=100, blank=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre_dispositivo or f'Credencial de {self.administrador}'
