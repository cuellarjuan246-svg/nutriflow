from django.contrib.auth.models import UserManager
from django.db import models

from app_productos.models import Producto
from app_usuarios.models import Usuario


class Cliente(Usuario):
    """Especialización de Usuario (herencia real de Django) para el rol cliente."""

    objects = UserManager()

    puntos_acumulados = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = 'cliente'
        verbose_name_plural = 'clientes'

    def save(self, *args, **kwargs):
        self.rol = Usuario.ROL_CLIENTE
        super().save(*args, **kwargs)

    def ver_historial_compras(self):
        return self.compras.all()


class Resena(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    calificacion = models.PositiveSmallIntegerField()
    comentario = models.CharField(max_length=300, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha']
        verbose_name_plural = 'reseñas'

    def __str__(self):
        return f'{self.cliente} → {self.producto} ({self.calificacion}★)'
