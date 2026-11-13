import csv
import datetime

from django.contrib import messages
from django.db.models import Avg, Count, Sum
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone

from app_usuarios.decorators import rol_requerido
from app_ventas.models import Venta

from .models import Reporte

RANGOS = {
    'hoy': 'Hoy',
    'semana': 'Últimos 7 días',
    'mes': 'Últimos 30 días',
    'todo': 'Todo',
    'personalizado': 'Fecha / rango personalizado',
}


def _ventas_del_rango(rango, desde=None, hasta=None):
    ventas = Venta.objects.filter(estado=Venta.ESTADO_COMPLETADA)
    hoy = timezone.localdate()

    if rango == 'hoy':
        ventas = ventas.filter(fecha__date=hoy)
    elif rango == 'semana':
        ventas = ventas.filter(fecha__date__gte=hoy - datetime.timedelta(days=7))
    elif rango == 'mes':
        ventas = ventas.filter(fecha__date__gte=hoy - datetime.timedelta(days=30))
    elif rango == 'personalizado':
        if desde:
            ventas = ventas.filter(fecha__date__gte=desde)
        if hasta:
            ventas = ventas.filter(fecha__date__lte=hasta)

    return ventas.select_related('cliente', 'vendedor').prefetch_related('detalles')


def _parsear_parametros(request):
    rango = request.GET.get('rango', 'hoy')
    if rango not in RANGOS:
        rango = 'hoy'

    desde = request.GET.get('desde', '').strip()
    hasta = request.GET.get('hasta', '').strip()

    if rango == 'personalizado' and not desde and not hasta:
        # Sin fecha/rango elegido todavía: no filtra por fecha (equivale a "Todo").
        pass

    return rango, desde, hasta


@rol_requerido('administrador')
def ver(request):
    rango, desde, hasta = _parsear_parametros(request)

    if rango == 'personalizado' and desde and hasta and hasta < desde:
        messages.error(request, 'La fecha "hasta" no puede ser anterior a la fecha "desde".')

    ventas = _ventas_del_rango(rango, desde, hasta)
    resumen = ventas.aggregate(ingresos=Sum('total'), pedidos=Count('id'), ticket=Avg('total'))

    contexto = {
        'rango': rango,
        'rangos': RANGOS,
        'desde': desde,
        'hasta': hasta,
        'ingresos_totales': resumen['ingresos'] or 0,
        'total_pedidos': resumen['pedidos'] or 0,
        'ticket_promedio': resumen['ticket'] or 0,
        'ventas': ventas,
        'seccion': 'reportes',
    }
    return render(request, 'app_reportes/reportes.html', contexto)


@rol_requerido('administrador')
def exportar(request):
    rango, desde, hasta = _parsear_parametros(request)
    ventas = _ventas_del_rango(rango, desde, hasta)

    if rango == 'personalizado':
        if desde and hasta:
            descripcion_rango = f'{desde} a {hasta}'
        elif desde:
            descripcion_rango = f'Desde {desde}'
        elif hasta:
            descripcion_rango = f'Hasta {hasta}'
        else:
            descripcion_rango = 'Personalizado (sin fechas)'
    else:
        descripcion_rango = RANGOS[rango]

    Reporte.objects.create(
        generado_por=request.user,
        tipo=Reporte.TIPO_VENTAS,
        rango_fechas=descripcion_rango,
    )

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="reporte_ventas_{rango}.csv"'

    escritor = csv.writer(response)
    escritor.writerow(['#', 'Fecha', 'Cliente', 'Canal', 'Método', 'Total'])
    for venta in ventas:
        escritor.writerow([
            venta.codigo, venta.fecha, venta.cliente or 'Cliente ocasional',
            venta.canal, venta.metodo_pago, venta.total,
        ])

    return response
