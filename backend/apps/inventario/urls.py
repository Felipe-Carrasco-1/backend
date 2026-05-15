from django.urls import path
from .views import (InventarioListCreateView, InventarioDetailView,
                    ajustar_stock, MovimientoListView, AlertaListView, resolver_alerta)

urlpatterns = [
    path('', InventarioListCreateView.as_view(), name='inventario-list'),
    path('<int:pk>/', InventarioDetailView.as_view(), name='inventario-detail'),
    path('<int:pk>/ajustar/', ajustar_stock, name='inventario-ajustar'),
    path('movimientos/', MovimientoListView.as_view(), name='movimiento-list'),
    path('alertas/', AlertaListView.as_view(), name='alerta-list'),
    path('alertas/<int:pk>/resolver/', resolver_alerta, name='alerta-resolver'),
]
