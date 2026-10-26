from django.db.models import Count, Sum
from django.shortcuts import render

from app_usuarios.decorators import rol_requerido

from .models import Pago

TEMPLATE = 'app_pagos/pagos.html'


@rol_requerido('administrador')
def historial(request):
    pagos = Pago.objects.select_related('venta', 'venta__cliente', 'venta__vendedor').order_by('-fecha')

    metodo = request.GET.get('metodo', '')
    if metodo:
        pagos = pagos.filter(metodo=metodo)

    resumen = (
        Pago.objects.values('metodo')
        .annotate(total=Sum('monto'), cantidad=Count('id'))
        .order_by('-total')
    )

    return render(request, TEMPLATE, {
        'vista': 'historial',
        'pagos': pagos,
        'resumen': resumen,
        'metodo': metodo,
        'metodos': Pago.METODOS,
        'seccion': 'pagos',
    })
