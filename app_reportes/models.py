from django.conf import settings
from django.db import models


class Reporte(models.Model):
    TIPO_VENTAS = 'ventas'
    TIPOS = [(TIPO_VENTAS, 'Ventas')]

    generado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    tipo = models.CharField(max_length=30, choices=TIPOS, default=TIPO_VENTAS)
    rango_fechas = models.CharField(max_length=60)
    fecha_generacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha_generacion']

    def __str__(self):
        return f'Reporte {self.get_tipo_display()} ({self.rango_fechas})'
