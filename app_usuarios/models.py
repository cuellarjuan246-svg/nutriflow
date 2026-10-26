from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    ROL_CLIENTE = 'cliente'
    ROL_VENDEDOR = 'vendedor'
    ROL_ADMINISTRADOR = 'administrador'
    ROLES = [
        (ROL_CLIENTE, 'Cliente'),
        (ROL_VENDEDOR, 'Vendedor'),
        (ROL_ADMINISTRADOR, 'Administrador'),
    ]

    telefono = models.CharField(max_length=20, blank=True)
    direccion = models.CharField(max_length=255, blank=True)
    rol = models.CharField(max_length=20, choices=ROLES, default=ROL_CLIENTE)
    foto_perfil = models.URLField(blank=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.get_full_name() or self.username

    @property
    def notificaciones_no_leidas(self):
        return self.notificaciones.filter(leida=False).count()


class Notificacion(models.Model):
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name='notificaciones'
    )
    titulo = models.CharField(max_length=120)
    mensaje = models.CharField(max_length=255)
    tipo = models.CharField(max_length=40, default='info')
    fecha = models.DateTimeField(auto_now_add=True)
    leida = models.BooleanField(default=False)

    class Meta:
        ordering = ['-fecha']

    def __str__(self):
        return self.titulo

    def marcar_leida(self):
        self.leida = True
        self.save(update_fields=['leida'])
