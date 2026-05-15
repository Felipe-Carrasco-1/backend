from rest_framework import generics
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from .models import Producto, Categoria
from .serializers import ProductoSerializer, CategoriaSerializer


def _get_forced_sucursal(request):
    """Si el usuario es ADMIN con sucursal asignada, devuelve su sucursal_id.
    Superadmin (sin sucursal) retorna None y puede filtrar libremente vía query param."""
    user = request.user
    if (user.is_authenticated
            and hasattr(user, 'rol') and user.rol
            and user.rol.nombre == 'ADMIN'
            and user.sucursal_id):
        return user.sucursal_id
    return None


class ProductoListCreateView(generics.ListCreateAPIView):
    serializer_class = ProductoSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['activo', 'categoria', 'sucursal']
    search_fields = ['nombre']

    def get_queryset(self):
        qs = Producto.objects.select_related('categoria', 'sucursal').all()
        forced = _get_forced_sucursal(self.request)
        if forced:
            # Mostrar productos que tienen inventario en esta sucursal
            # O que tienen la sucursal asignada directamente
            from apps.inventario.models import Inventario
            productos_en_inventario = Inventario.objects.filter(
                sucursal_id=forced
            ).values_list('producto_id', flat=True)
            return qs.filter(id__in=productos_en_inventario)
        return qs

    def perform_create(self, serializer):
        forced = _get_forced_sucursal(self.request)
        if forced:
            serializer.save(sucursal_id=forced)
        else:
            serializer.save()


class ProductoDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProductoSerializer

    def get_queryset(self):
        qs = Producto.objects.select_related('categoria', 'sucursal').all()
        forced = _get_forced_sucursal(self.request)
        if forced:
            from apps.inventario.models import Inventario
            productos_en_inventario = Inventario.objects.filter(
                sucursal_id=forced
            ).values_list('producto_id', flat=True)
            return qs.filter(id__in=productos_en_inventario)
        return qs


class CategoriaListCreateView(generics.ListCreateAPIView):
    serializer_class = CategoriaSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['sucursal']

    def get_queryset(self):
        qs = Categoria.objects.select_related('sucursal').all()
        forced = _get_forced_sucursal(self.request)
        if forced:
            return qs.filter(sucursal_id=forced)
        return qs

    def perform_create(self, serializer):
        forced = _get_forced_sucursal(self.request)
        if forced:
            serializer.save(sucursal_id=forced)
        else:
            serializer.save()


class CategoriaDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CategoriaSerializer

    def get_queryset(self):
        qs = Categoria.objects.select_related('sucursal').all()
        forced = _get_forced_sucursal(self.request)
        if forced:
            return qs.filter(sucursal_id=forced)
        return qs
