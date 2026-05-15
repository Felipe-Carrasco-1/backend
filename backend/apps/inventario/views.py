from django.utils import timezone
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Inventario, MovimientoStock, AlertaStock
from .serializers import (InventarioSerializer, AjusteStockSerializer,
                           MovimientoStockSerializer, AlertaStockSerializer)


def _get_forced_sucursal(request):
    """Devuelve sucursal_id si el usuario es ADMIN de sucursal. None si es superadmin."""
    user = request.user
    if (user.is_authenticated
            and hasattr(user, 'rol') and user.rol
            and user.rol.nombre == 'ADMIN'
            and user.sucursal_id):
        return user.sucursal_id
    return None


class InventarioListCreateView(generics.ListCreateAPIView):
    serializer_class = InventarioSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['sucursal', 'activo', 'producto', 'producto__activo']

    def get_queryset(self):
        qs = Inventario.objects.select_related('producto', 'sucursal').all()
        forced = _get_forced_sucursal(self.request)
        if forced:
            return qs.filter(sucursal_id=forced)
        return qs


class InventarioDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = InventarioSerializer

    def get_queryset(self):
        qs = Inventario.objects.select_related('producto', 'sucursal').all()
        forced = _get_forced_sucursal(self.request)
        if forced:
            return qs.filter(sucursal_id=forced)
        return qs


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def ajustar_stock(request, pk):
    """Endpoint para ajustar stock manualmente (entrada o ajuste)."""
    try:
        inventario = Inventario.objects.get(pk=pk)
    except Inventario.DoesNotExist:
        return Response({'detail': 'No encontrado'}, status=status.HTTP_404_NOT_FOUND)

    # Verificar acceso de admin de sucursal
    forced = _get_forced_sucursal(request)
    if forced and inventario.sucursal_id != forced:
        return Response({'detail': 'Sin acceso a esta sucursal.'}, status=status.HTTP_403_FORBIDDEN)

    serializer = AjusteStockSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    cantidad_anterior = inventario.cantidad
    nueva_cantidad = cantidad_anterior + serializer.validated_data['cantidad']
    if nueva_cantidad < 0:
        return Response({'detail': 'La cantidad no puede quedar negativa'}, status=status.HTTP_400_BAD_REQUEST)

    inventario.cantidad = nueva_cantidad
    inventario.save()

    MovimientoStock.objects.create(
        inventario=inventario,
        tipo=serializer.validated_data['tipo'],
        cantidad=serializer.validated_data['cantidad'],
        cantidad_anterior=cantidad_anterior,
        cantidad_posterior=nueva_cantidad,
        motivo=serializer.validated_data.get('motivo', ''),
        usuario=request.user,
    )
    return Response(InventarioSerializer(inventario).data)


class MovimientoListView(generics.ListAPIView):
    serializer_class = MovimientoStockSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['inventario', 'tipo']

    def get_queryset(self):
        qs = MovimientoStock.objects.select_related(
            'inventario__producto', 'inventario__sucursal', 'usuario'
        ).all()
        forced = _get_forced_sucursal(self.request)
        if forced:
            return qs.filter(inventario__sucursal_id=forced)
        return qs


class AlertaListView(generics.ListAPIView):
    serializer_class = AlertaStockSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['estado', 'inventario__sucursal']

    def get_queryset(self):
        qs = AlertaStock.objects.select_related(
            'inventario__producto', 'inventario__sucursal'
        ).all()
        forced = _get_forced_sucursal(self.request)
        if forced:
            return qs.filter(inventario__sucursal_id=forced)
        return qs


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def resolver_alerta(request, pk):
    try:
        alerta = AlertaStock.objects.get(pk=pk)
        forced = _get_forced_sucursal(request)
        if forced and alerta.inventario.sucursal_id != forced:
            return Response({'detail': 'Sin acceso.'}, status=status.HTTP_403_FORBIDDEN)
        alerta.estado = AlertaStock.RESUELTA
        alerta.resuelta_en = timezone.now()
        alerta.save()
        return Response(AlertaStockSerializer(alerta).data)
    except AlertaStock.DoesNotExist:
        return Response({'detail': 'No encontrada'}, status=status.HTTP_404_NOT_FOUND)
