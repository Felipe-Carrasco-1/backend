from django.utils import timezone
from django.db.models import Sum
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from apps.ventas.models import Venta
from .models import AperturaCaja
from .serializers import AperturaCajaSerializer, AbrirCajaSerializer, CerrarCajaSerializer


def _get_forced_sucursal(request):
    user = request.user
    if (user.is_authenticated
            and hasattr(user, 'rol') and user.rol
            and user.rol.nombre == 'ADMIN'
            and user.sucursal_id):
        return user.sucursal_id
    return None


class CajaListView(generics.ListAPIView):
    serializer_class = AperturaCajaSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['sucursal', 'estado', 'cajero']

    def get_queryset(self):
        qs = AperturaCaja.objects.select_related('sucursal', 'cajero').all()
        desde = self.request.query_params.get('desde')
        hasta = self.request.query_params.get('hasta')
        if desde:
            qs = qs.filter(apertura__date__gte=desde)
        if hasta:
            qs = qs.filter(apertura__date__lte=hasta)
        forced = _get_forced_sucursal(self.request)
        if forced:
            qs = qs.filter(sucursal_id=forced)
        return qs


class CajaDetailView(generics.RetrieveAPIView):
    serializer_class = AperturaCajaSerializer
    queryset = AperturaCaja.objects.select_related('sucursal', 'cajero').all()


class AbrirCajaView(APIView):
    def post(self, request):
        serializer = AbrirCajaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        sucursal_id = serializer.validated_data['sucursal']

        # Verificar que no haya caja abierta en esa sucursal
        if AperturaCaja.objects.filter(sucursal_id=sucursal_id, estado=AperturaCaja.ABIERTA).exists():
            return Response(
                {'detail': 'Ya existe una caja abierta en esta sucursal.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        from apps.sucursales.models import Sucursal
        try:
            sucursal = Sucursal.objects.get(pk=sucursal_id)
        except Sucursal.DoesNotExist:
            return Response({'detail': 'Sucursal no encontrada.'}, status=status.HTTP_404_NOT_FOUND)

        caja = AperturaCaja.objects.create(
            sucursal=sucursal,
            cajero=request.user,
            monto_inicial=serializer.validated_data['monto_inicial'],
        )
        return Response(AperturaCajaSerializer(caja).data, status=status.HTTP_201_CREATED)


class CerrarCajaView(APIView):
    def patch(self, request, pk):
        try:
            caja = AperturaCaja.objects.get(pk=pk)
        except AperturaCaja.DoesNotExist:
            return Response({'detail': 'Caja no encontrada.'}, status=status.HTTP_404_NOT_FOUND)

        if caja.estado == AperturaCaja.CERRADA:
            return Response({'detail': 'La caja ya está cerrada.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = CerrarCajaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Calcular total de ventas en EFECTIVO para el arqueo físico
        from apps.ventas.models import Venta
        total_efectivo = caja.ventas.filter(
            estado=Venta.COMPLETADA, 
            metodo_pago=Venta.EFECTIVO
        ).aggregate(total=Sum('total'))['total'] or 0
        
        monto_esperado = caja.monto_inicial + total_efectivo
        monto_final = serializer.validated_data['monto_final']
        diferencia = monto_final - monto_esperado

        caja.monto_final = monto_final
        caja.monto_esperado = monto_esperado
        caja.diferencia = diferencia
        caja.estado = AperturaCaja.CERRADA
        caja.cierre = timezone.now()
        caja.observacion_cierre = serializer.validated_data.get('observacion_cierre', '')
        caja.save()

        return Response(AperturaCajaSerializer(caja).data)


class CajaActivaView(APIView):
    """Devuelve la caja activa de una sucursal dada."""
    def get(self, request):
        sucursal_id = request.query_params.get('sucursal')
        if not sucursal_id:
            sucursal_id = getattr(request.user.sucursal, 'id', None)
        try:
            caja = AperturaCaja.objects.get(sucursal_id=sucursal_id, estado=AperturaCaja.ABIERTA)
            return Response(AperturaCajaSerializer(caja).data)
        except AperturaCaja.DoesNotExist:
            return Response(None)
