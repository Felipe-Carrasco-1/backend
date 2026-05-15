from django.contrib import admin
from .models import Venta, DetalleVenta

class DetalleInline(admin.TabularInline):
    model = DetalleVenta
    extra = 0

@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    list_display = ['id', 'sucursal', 'cajero', 'total', 'metodo_pago', 'estado', 'fecha']
    list_filter = ['sucursal', 'estado', 'metodo_pago']
    inlines = [DetalleInline]
