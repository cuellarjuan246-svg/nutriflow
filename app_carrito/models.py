from decimal import Decimal

from django.conf import settings
from django.db import models

from app_productos.models import Producto


class Carrito(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='carrito'
    )
    cupon_codigo = models.CharField(max_length=30, blank=True)

    def __str__(self):
        return f'Carrito de {self.usuario}'

    @property
    def subtotal(self):
        total = sum((d.subtotal for d in self.detalles.all()), Decimal('0'))
        return total

    @property
    def descuento(self):
        from app_promociones.models import Promocion

        promo = Promocion.vigente_por_codigo(self.cupon_codigo)
        if not promo:
            return Decimal('0')
        return self.subtotal - promo.aplicar_descuento(self.subtotal)

    @property
    def total(self):
        return self.subtotal - self.descuento

    def vaciar(self):
        self.detalles.all().delete()
        self.cupon_codigo = ''
        self.save(update_fields=['cupon_codigo'])

    def registrar_venta(self, cliente, vendedor, metodo_montos):
        """
        Crea una Venta a partir del contenido del carrito, descuenta stock,
        registra el/los pago(s) (soporta pago combinado) y vacía el carrito.
        metodo_montos: lista de tuplas (metodo, monto).
        """
        from app_pagos.models import procesar_pago
        from app_ventas.models import DetalleVenta, Venta

        detalles = list(self.detalles.select_related('producto'))
        if not detalles:
            raise ValueError('El carrito está vacío.')

        for detalle in detalles:
            if detalle.cantidad > detalle.producto.stock:
                raise ValueError(f'No hay stock suficiente de {detalle.producto.nombre}.')

        metodo_principal = metodo_montos[0][0] if len(metodo_montos) == 1 else 'combinado'

        venta = Venta.objects.create(
            cliente=cliente,
            vendedor=vendedor,
            subtotal=self.subtotal,
            descuento=self.descuento,
            total=self.total,
            metodo_pago=metodo_principal,
        )

        for detalle in detalles:
            DetalleVenta.objects.create(
                venta=venta,
                producto=detalle.producto,
                nombre_producto=detalle.producto.nombre,
                cantidad=detalle.cantidad,
                precio_unitario=detalle.precio_unitario,
            )
            detalle.producto.stock -= detalle.cantidad
            detalle.producto.save(update_fields=['stock'])

        procesar_pago(venta, metodo_montos)
        self.vaciar()
        return venta


class DetalleCarrito(models.Model):
    carrito = models.ForeignKey(Carrito, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=1)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        unique_together = ('carrito', 'producto')

    @property
    def subtotal(self):
        return (self.precio_unitario * self.cantidad).quantize(Decimal('0.01'))

    def calcular_subtotal(self):
        return self.subtotal
