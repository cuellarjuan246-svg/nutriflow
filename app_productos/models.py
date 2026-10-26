from django.db import models

from app_categorias.models import Categoria


class Producto(models.Model):
    UMBRAL_STOCK_BAJO = 10

    nombre = models.CharField(max_length=120)
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='productos'
    )
    descripcion = models.TextField(blank=True)
    objetivo = models.CharField(
        max_length=80,
        blank=True,
        help_text='Ej: Ganar masa muscular'
    )
    modo_uso = models.CharField(max_length=160, blank=True)
    ingredientes = models.TextField(blank=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    imagen = models.URLField(blank=True)
    codigo_qr = models.CharField(max_length=60, blank=True)
    estado = models.BooleanField(default=True, help_text='Producto activo/visible en el catálogo')
    fecha_registro = models.DateTimeField(auto_now_add=True)
    fecha_vencimiento = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return self.nombre

    def activar(self):
        self.estado = True
        self.save(update_fields=['estado'])

    def desactivar(self):
        self.estado = False
        self.save(update_fields=['estado'])

    @property
    def disponible(self):
        return self.estado and self.stock > 0
