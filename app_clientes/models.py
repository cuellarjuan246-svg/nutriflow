from django.conf import settings
from django.db import models

from app_productos.models import Producto


class Cliente(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cliente'
    )
    puntos_acumulados = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.usuario.get_full_name() or self.usuario.username

    def ver_historial_compras(self):
        return self.usuario.compras.all()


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
