from decimal import Decimal

from django.conf import settings
from django.db import models

from app_productos.models import Producto


class Venta(models.Model):
    ESTADO_COMPLETADA = 'completada'
    ESTADO_CANCELADA = 'cancelada'
    ESTADOS = [
        (ESTADO_COMPLETADA, 'Completada'),
        (ESTADO_CANCELADA, 'Cancelada'),
    ]

    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='compras',
        limit_choices_to={'rol': 'cliente'}
    )
    vendedor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ventas_realizadas',
        limit_choices_to={'rol': 'vendedor'},
        help_text='Vacío = venta online hecha directamente por el cliente'
    )
    fecha = models.DateTimeField(auto_now_add=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    descuento = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    metodo_pago = models.CharField(max_length=30, blank=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default=ESTADO_COMPLETADA)

    class Meta:
        ordering = ['-fecha']

    def __str__(self):
        return f'Venta #{self.pk}'

    @property
    def codigo(self):
        return f'S{self.fecha:%y%m%d}{self.pk:04d}' if self.pk else ''

    @property
    def canal(self):
        return self.vendedor.get_full_name() if self.vendedor else 'Venta Online'

    def anular(self):
        if self.estado == self.ESTADO_CANCELADA:
            return
        for detalle in self.detalles.all():
            if detalle.producto:
                detalle.producto.stock += detalle.cantidad
                detalle.producto.save(update_fields=['stock'])
        self.estado = self.ESTADO_CANCELADA
        self.save(update_fields=['estado'])


class DetalleVenta(models.Model):
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(
        Producto, on_delete=models.SET_NULL, null=True, related_name='detalles_venta'
    )
    nombre_producto = models.CharField(max_length=120)
    cantidad = models.PositiveIntegerField()
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def subtotal(self):
        return (self.precio_unitario * self.cantidad).quantize(Decimal('0.01'))

    def __str__(self):
        return f'{self.cantidad} x {self.nombre_producto}'
