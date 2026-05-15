from rest_framework import serializers
from .models import Inventario, MovimientoStock, AlertaStock


class InventarioSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.CharField(source='producto.nombre', read_only=True)
    producto_precio = serializers.DecimalField(source='producto.precio', max_digits=10, decimal_places=2, read_only=True)
    sucursal_nombre = serializers.CharField(source='sucursal.nombre', read_only=True)
    estado_stock = serializers.ReadOnlyField()

    class Meta:
        model = Inventario
        fields = ['id', 'producto', 'producto_nombre', 'producto_precio',
                  'sucursal', 'sucursal_nombre', 'cantidad', 'stock_minimo',
                  'activo', 'estado_stock', 'actualizado_en']


class AjusteStockSerializer(serializers.Serializer):
    cantidad = serializers.IntegerField()
    tipo = serializers.ChoiceField(choices=['ENTRADA', 'AJUSTE'])
    motivo = serializers.CharField(required=False, allow_blank=True)


class MovimientoStockSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.CharField(source='inventario.producto.nombre', read_only=True)
    sucursal_nombre = serializers.CharField(source='inventario.sucursal.nombre', read_only=True)
    usuario_nombre = serializers.CharField(source='usuario.username', read_only=True)

    class Meta:
        model = MovimientoStock
        fields = ['id', 'inventario', 'producto_nombre', 'sucursal_nombre',
                  'tipo', 'cantidad', 'cantidad_anterior', 'cantidad_posterior',
                  'motivo', 'usuario_nombre', 'fecha']


class AlertaStockSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.CharField(source='inventario.producto.nombre', read_only=True)
    sucursal_nombre = serializers.CharField(source='inventario.sucursal.nombre', read_only=True)
    cantidad_actual = serializers.IntegerField(source='inventario.cantidad', read_only=True)
    stock_minimo = serializers.IntegerField(source='inventario.stock_minimo', read_only=True)

    class Meta:
        model = AlertaStock
        fields = ['id', 'inventario', 'producto_nombre', 'sucursal_nombre',
                  'nivel', 'estado', 'cantidad_actual', 'stock_minimo', 'creada_en', 'resuelta_en']
