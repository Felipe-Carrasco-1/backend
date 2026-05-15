from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Cliente
from .serializers import ClienteSerializer

class ClienteViewSet(viewsets.ModelViewSet):
    serializer_class = ClienteSerializer

    def get_queryset(self):
        qs = Cliente.objects.all()
        solo_reales = self.request.query_params.get('solo_reales')
        if solo_reales:
            qs = qs.exclude(nombre='Tarjeta Nueva')
        return qs.order_by('-fecha_registro')

    @action(detail=True, methods=['post'])
    def sumar(self, request, pk=None):
        cliente = self.get_object()
        cliente.sellos += 1
        cliente.save()
        return Response({'status': 'sello_sumado', 'sellos': cliente.sellos})

    @action(detail=True, methods=['post'])
    def canjear(self, request, pk=None):
        cliente = self.get_object()
        if cliente.sellos >= 7:
            cliente.sellos -= 7
            cliente.save()
            return Response({'status': 'canje_exitoso', 'sellos_restantes': cliente.sellos})
        return Response({'error': 'No tiene suficientes sellos'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def lote(self, request):
        cantidad = int(request.data.get('cantidad', 10))
        nuevos = []
        for _ in range(cantidad):
            nuevos.append(Cliente(nombre="Tarjeta Nueva"))
        creados = Cliente.objects.bulk_create(nuevos)
        uuids = [str(c.id) for c in creados]
        return Response({'uuids': uuids})
