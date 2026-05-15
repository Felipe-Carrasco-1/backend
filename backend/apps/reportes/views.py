from django.db.models import Sum, Count, Avg, F
from rest_framework.views import APIView
from rest_framework.response import Response
from apps.ventas.models import Venta, DetalleVenta
from apps.inventario.models import Inventario, AlertaStock
from apps.caja.models import AperturaCaja


def _get_forced_sucursal(request):
    user = request.user
    if (user.is_authenticated
            and hasattr(user, 'rol') and user.rol
            and user.rol.nombre == 'ADMIN'
            and user.sucursal_id):
        return user.sucursal_id
    return None


class ReporteVentasView(APIView):
    """Reporte de ventas filtrado por rango de fechas y/o sucursal."""
    def get(self, request):
        desde = request.query_params.get('desde')
        hasta = request.query_params.get('hasta')
        sucursal_id = _get_forced_sucursal(request) or request.query_params.get('sucursal')

        qs = Venta.objects.filter(estado=Venta.COMPLETADA)
        if desde:
            qs = qs.filter(fecha__date__gte=desde)
        if hasta:
            qs = qs.filter(fecha__date__lte=hasta)
        if sucursal_id:
            qs = qs.filter(sucursal_id=sucursal_id)

        resumen = qs.aggregate(
            total_ventas=Count('id'),
            ingresos_totales=Sum('total'),
            ticket_promedio=Avg('total'),
        )

        por_metodo = list(
            qs.values('metodo_pago')
            .annotate(cantidad=Count('id'), total=Sum('total'))
            .order_by('-total')
        )

        por_dia = list(
            qs.values(dia=F('fecha__date'))
            .annotate(cantidad=Count('id'), total=Sum('total'))
            .order_by('dia')
        )

        # Top 10 productos más vendidos
        top_productos = list(
            DetalleVenta.objects.filter(venta__in=qs)
            .values('producto__nombre')
            .annotate(unidades=Sum('cantidad'), ingresos=Sum('subtotal'))
            .order_by('-unidades')[:10]
        )

        return Response({
            'resumen': resumen,
            'por_metodo_pago': por_metodo,
            'ventas_por_dia': por_dia,
            'top_productos': top_productos,
            'sucursal_forzada': sucursal_id,
        })


class ReporteInventarioView(APIView):
    """Estado actual del inventario, con filtro por sucursal."""
    def get(self, request):
        sucursal_id = _get_forced_sucursal(request) or request.query_params.get('sucursal')
        qs = Inventario.objects.select_related('producto', 'sucursal').all()
        if sucursal_id:
            qs = qs.filter(sucursal_id=sucursal_id)

        agotados = qs.filter(cantidad=0).count()
        bajo_minimo = qs.filter(cantidad__gt=0, cantidad__lte=F('stock_minimo')).count()
        alertas_pendientes = AlertaStock.objects.filter(
            estado=AlertaStock.PENDIENTE,
            **({'inventario__sucursal_id': sucursal_id} if sucursal_id else {})
        ).count()

        items = list(
            qs.values(
                'id', 'producto__nombre', 'sucursal__nombre',
                'cantidad', 'stock_minimo', 'activo'
            ).order_by('cantidad')
        )

        return Response({
            'resumen': {
                'total_productos': qs.count(),
                'agotados': agotados,
                'bajo_minimo': bajo_minimo,
                'alertas_pendientes': alertas_pendientes,
            },
            'items': items,
        })


class ReporteCajaView(APIView):
    """Resumen de cajas cerradas en un rango de fechas."""
    def get(self, request):
        desde = request.query_params.get('desde')
        hasta = request.query_params.get('hasta')
        sucursal_id = _get_forced_sucursal(request) or request.query_params.get('sucursal')

        qs = AperturaCaja.objects.select_related('sucursal', 'cajero').filter(estado=AperturaCaja.CERRADA)
        if desde:
            qs = qs.filter(apertura__date__gte=desde)
        if hasta:
            qs = qs.filter(apertura__date__lte=hasta)
        if sucursal_id:
            qs = qs.filter(sucursal_id=sucursal_id)

        resumen = qs.aggregate(
            total_cajas=Count('id'),
            ingresos_totales=Sum('monto_esperado'),
            diferencia_total=Sum('diferencia'),
        )

        cajas = list(
            qs.values(
                'id', 'sucursal__nombre', 'cajero__username',
                'monto_inicial', 'monto_final', 'monto_esperado',
                'diferencia', 'apertura', 'cierre'
            ).order_by('-apertura')
        )

        return Response({'resumen': resumen, 'cajas': cajas})
