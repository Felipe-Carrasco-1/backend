from django.contrib import admin
from .models import AperturaCaja

@admin.register(AperturaCaja)
class AperturaCajaAdmin(admin.ModelAdmin):
    list_display = ['id', 'sucursal', 'cajero', 'monto_inicial', 'monto_final', 'estado', 'apertura', 'cierre']
    list_filter = ['sucursal', 'estado']
    readonly_fields = ['apertura', 'cierre', 'monto_esperado', 'diferencia']
