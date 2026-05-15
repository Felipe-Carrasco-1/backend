from rest_framework import serializers
from .models import AperturaCaja


class AperturaCajaSerializer(serializers.ModelSerializer):
    cajero_nombre = serializers.CharField(source='cajero.username', read_only=True)
    sucursal_nombre = serializers.CharField(source='sucursal.nombre', read_only=True)
    total_ventas = serializers.SerializerMethodField()
    monto_inicial = serializers.IntegerField()
    monto_final = serializers.IntegerField(required=False, allow_null=True)
    monto_esperado = serializers.IntegerField(read_only=True)
    diferencia = serializers.IntegerField(read_only=True)

    class Meta:
        model = AperturaCaja
        fields = ['id', 'sucursal', 'sucursal_nombre', 'cajero', 'cajero_nombre',
                  'monto_inicial', 'monto_final', 'monto_esperado', 'diferencia',
                  'estado', 'observacion_cierre', 'apertura', 'cierre', 'total_ventas', 'total_efectivo']
        read_only_fields = ['cajero', 'estado', 'monto_final', 'monto_esperado',
                            'diferencia', 'cierre']

    def get_total_ventas(self, obj):
        from apps.ventas.models import Venta
        total = obj.ventas.filter(estado=Venta.COMPLETADA).aggregate(
            total=__import__('django.db.models', fromlist=['Sum']).Sum('total')
        )['total'] or 0
        return int(total)

    total_efectivo = serializers.SerializerMethodField()
    def get_total_efectivo(self, obj):
        from apps.ventas.models import Venta
        total = obj.ventas.filter(estado=Venta.COMPLETADA, metodo_pago=Venta.EFECTIVO).aggregate(
            total=__import__('django.db.models', fromlist=['Sum']).Sum('total')
        )['total'] or 0
        return int(total)


class AbrirCajaSerializer(serializers.Serializer):
    sucursal = serializers.IntegerField()
    monto_inicial = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=0)


class CerrarCajaSerializer(serializers.Serializer):
    monto_final = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=0)
    observacion_cierre = serializers.CharField(required=False, allow_blank=True)
