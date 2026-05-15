from django.urls import path
from .views import ReporteVentasView, ReporteInventarioView, ReporteCajaView

urlpatterns = [
    path('ventas/', ReporteVentasView.as_view(), name='reporte-ventas'),
    path('inventario/', ReporteInventarioView.as_view(), name='reporte-inventario'),
    path('caja/', ReporteCajaView.as_view(), name='reporte-caja'),
]
