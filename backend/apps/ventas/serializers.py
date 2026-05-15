from rest_framework import serializers
from django.db import transaction
from .models import Venta, DetalleVenta
from apps.inventario.models import Inventario, MovimientoStock


class DetalleVentaSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.CharField(source='producto.nombre', read_only=True)

    class Meta:
        model = DetalleVenta
        fields = ['id', 'producto', 'producto_nombre', 'cantidad', 'precio_unitario', 'subtotal']
        read_only_fields = ['subtotal']


class DetalleVentaInputSerializer(serializers.Serializer):
    producto = serializers.IntegerField()
    cantidad = serializers.IntegerField(min_value=1)


class VentaSerializer(serializers.ModelSerializer):
    detalles = DetalleVentaSerializer(many=True, read_only=True)
    cajero_nombre = serializers.CharField(source='cajero.username', read_only=True)
    sucursal_nombre = serializers.CharField(source='sucursal.nombre', read_only=True)

    class Meta:
        model = Venta
        fields = ['id', 'sucursal', 'sucursal_nombre', 'cajero', 'cajero_nombre',
                  'caja', 'estado', 'metodo_pago', 'total', 'monto_recibido',
                  'vuelto', 'nota', 'referencia', 'fecha', 'detalles']
        read_only_fields = ['cajero', 'total', 'vuelto', 'fecha']


class CrearVentaSerializer(serializers.Serializer):
    sucursal = serializers.IntegerField()
    metodo_pago = serializers.ChoiceField(choices=['EFECTIVO', 'DEBITO', 'CREDITO', 'TARJETA', 'TRANSFERENCIA'])
    monto_recibido = serializers.DecimalField(max_digits=12, decimal_places=2)
    nota = serializers.CharField(required=False, allow_blank=True)
    referencia = serializers.CharField(required=False, allow_blank=True, max_length=100)
    caja = serializers.IntegerField(required=False, allow_null=True)
    items = DetalleVentaInputSerializer(many=True)

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError('La venta debe tener al menos un producto.')
        return items

    @transaction.atomic
    def create_venta(self, usuario):
        from apps.sucursales.models import Sucursal
        from apps.productos.models import Producto
        from apps.caja.models import AperturaCaja

        data = self.validated_data
        sucursal = Sucursal.objects.get(pk=data['sucursal'])
        caja = None
        if data.get('caja'):
            try:
                caja = AperturaCaja.objects.get(pk=data['caja'], estado='ABIERTA')
            except AperturaCaja.DoesNotExist:
                pass

        venta = Venta(
            sucursal=sucursal,
            cajero=usuario,
            caja=caja,
            metodo_pago=data['metodo_pago'],
            monto_recibido=data['monto_recibido'],
            nota=data.get('nota', ''),
            referencia=data.get('referencia', ''),
            estado=Venta.COMPLETADA,
        )

        total = 0
        detalles = []
        for item in data['items']:
            producto = Producto.objects.get(pk=item['producto'])
            # Validar y descontar inventario
            try:
                inv = Inventario.objects.select_for_update().get(
                    producto=producto, sucursal=sucursal
                )
            except Inventario.DoesNotExist:
                raise serializers.ValidationError(
                    f'Producto "{producto.nombre}" no tiene inventario en esta sucursal.'
                )
            if not inv.activo or inv.cantidad < item['cantidad']:
                raise serializers.ValidationError(
                    f'Stock insuficiente para "{producto.nombre}". Disponible: {inv.cantidad}'
                )

            cantidad_anterior = inv.cantidad
            inv.cantidad -= item['cantidad']
            inv.save()

            MovimientoStock.objects.create(
                inventario=inv,
                tipo=MovimientoStock.SALIDA,
                cantidad=-item['cantidad'],
                cantidad_anterior=cantidad_anterior,
                cantidad_posterior=inv.cantidad,
                motivo=f'Venta',
                usuario=usuario,
            )

            subtotal = producto.precio * item['cantidad']
            total += subtotal
            detalles.append(DetalleVenta(
                venta=venta,
                producto=producto,
                cantidad=item['cantidad'],
                precio_unitario=producto.precio,
                subtotal=subtotal,
            ))

        venta.total = total
        venta.vuelto = max(data['monto_recibido'] - total, 0)
        venta.save()
        DetalleVenta.objects.bulk_create(detalles)
        return venta
