import csv
import datetime

from django.db.models import Avg, Count, Sum
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from app_usuarios.decorators import rol_requerido
from app_ventas.models import Venta

from .models import Reporte

RANGOS = {
    'hoy': 'Hoy',
    'semana': 'Últimos 7 días',
    'mes': 'Últimos 30 días',
    'todo': 'Todo',
}


def _ventas_del_rango(rango):
    ventas = Venta.objects.filter(estado=Venta.ESTADO_COMPLETADA)
    hoy = timezone.localdate()

    if rango == 'hoy':
        ventas = ventas.filter(fecha__date=hoy)
    elif rango == 'semana':
        ventas = ventas.filter(fecha__date__gte=hoy - datetime.timedelta(days=7))
    elif rango == 'mes':
        ventas = ventas.filter(fecha__date__gte=hoy - datetime.timedelta(days=30))

    return ventas.select_related('cliente', 'vendedor').prefetch_related('detalles')


@rol_requerido('administrador')
def ver(request):
    rango = request.GET.get('rango', 'hoy')
    if rango not in RANGOS:
        rango = 'hoy'

    ventas = _ventas_del_rango(rango)
    resumen = ventas.aggregate(ingresos=Sum('total'), pedidos=Count('id'), ticket=Avg('total'))

    contexto = {
        'rango': rango,
        'rangos': RANGOS,
        'ingresos_totales': resumen['ingresos'] or 0,
        'total_pedidos': resumen['pedidos'] or 0,
        'ticket_promedio': resumen['ticket'] or 0,
        'ventas': ventas,
        'seccion': 'reportes',
    }
    return render(request, 'app_reportes/reportes.html', contexto)


@rol_requerido('administrador')
def exportar(request):
    rango = request.GET.get('rango', 'hoy')
    if rango not in RANGOS:
        rango = 'hoy'
    ventas = _ventas_del_rango(rango)

    Reporte.objects.create(
        generado_por=request.user,
        tipo=Reporte.TIPO_VENTAS,
        rango_fechas=RANGOS[rango],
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
