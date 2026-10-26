from django.db import models

from app_ventas.models import Venta


class Pago(models.Model):
    METODOS = [
        ('efectivo', 'Efectivo'),
        ('tarjeta', 'Tarjeta'),
        ('transferencia', 'Transferencia'),
        ('puntos', 'Puntos de fidelidad'),
    ]

    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name='pagos')
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    metodo = models.CharField(max_length=20, choices=METODOS)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.get_metodo_display()} - ${self.monto}'


def validar_pago(monto):
    """Simulación de validación: solo falla si el monto no es positivo."""
    return monto is not None and monto > 0


def procesar_pago(venta, metodo_montos):
    """
    Crea un Pago por cada (metodo, monto) recibido (soporta pago combinado,
    ej: 60% efectivo + 40% tarjeta). Devuelve la lista de pagos creados.
    """
    pagos = []
    for metodo, monto in metodo_montos:
        if not validar_pago(monto):
            continue
        pagos.append(Pago.objects.create(venta=venta, metodo=metodo, monto=monto))
    return pagos
