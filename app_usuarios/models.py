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

    email = models.EmailField('email address', blank=False, unique=True)
    telefono = models.CharField(max_length=20, blank=False)
    direccion = models.CharField(max_length=255, blank=False)
    rol = models.CharField(max_length=20, choices=ROLES, default=ROL_CLIENTE)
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


class CodigoVerificacion(models.Model):
    """Código de 6 dígitos enviado al correo o por SMS para confirmar que existe y es del usuario."""

    MAX_INTENTOS = 5

    CANAL_CORREO = 'correo'
    CANAL_SMS = 'sms'
    CANALES = [(CANAL_CORREO, 'Correo electrónico'), (CANAL_SMS, 'SMS al teléfono')]

    usuario = models.ForeignKey(
        Usuario, on_delete=models.CASCADE, related_name='codigos_verificacion'
    )
    canal = models.CharField(max_length=10, choices=CANALES, blank=False)
    codigo_hash = models.CharField(max_length=128)
    creado = models.DateTimeField(auto_now=True)
    intentos = models.PositiveSmallIntegerField(default=0)
    verificado = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['usuario', 'canal'], name='un_codigo_por_canal'),
        ]

    def __str__(self):
        return f'Código {self.canal} de {self.usuario.email}'
