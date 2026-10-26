from decimal import Decimal

from django.db import models
from django.utils import timezone

from app_productos.models import Producto


class Promocion(models.Model):
    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='promociones',
        help_text='Déjalo vacío para un cupón de carrito (por código).'
    )
    codigo = models.CharField(
        max_length=30,
        blank=True,
        help_text='Código que el cliente ingresa en el carrito, ej: DESCUENTO10'
    )
    porcentaje_descuento = models.PositiveIntegerField()
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    activa = models.BooleanField(default=True)

    class Meta:
        ordering = ['-fecha_inicio']

    def __str__(self):
        objetivo = self.producto.nombre if self.producto else (self.codigo or 'cupón')
        return f'{objetivo} (-{self.porcentaje_descuento}%)'

    def esta_vigente(self):
        hoy = timezone.localdate()
        return self.activa and self.fecha_inicio <= hoy <= self.fecha_fin

    def activar(self):
        self.activa = True
        self.save(update_fields=['activa'])

    def desactivar(self):
        self.activa = False
        self.save(update_fields=['activa'])

    def aplicar_descuento(self, monto):
        factor = Decimal('1') - (Decimal(self.porcentaje_descuento) / Decimal('100'))
        return (Decimal(monto) * factor).quantize(Decimal('0.01'))

    @classmethod
    def vigente_para(cls, producto):
        hoy = timezone.localdate()
        return cls.objects.filter(
            producto=producto,
            activa=True,
            fecha_inicio__lte=hoy,
            fecha_fin__gte=hoy
        ).first()

    @classmethod
    def vigente_por_codigo(cls, codigo):
        if not codigo:
            return None
        hoy = timezone.localdate()
        return cls.objects.filter(
            codigo__iexact=codigo.strip(),
            activa=True,
            fecha_inicio__lte=hoy,
            fecha_fin__gte=hoy
        ).first()


def precio_con_descuento(producto):
    promo = Promocion.vigente_para(producto)
    return promo.aplicar_descuento(producto.precio) if promo else producto.precio
