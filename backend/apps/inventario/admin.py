from django.contrib import admin
from .models import Inventario, MovimientoStock, AlertaStock

@admin.register(Inventario)
class InventarioAdmin(admin.ModelAdmin):
    list_display = ['producto', 'sucursal', 'cantidad', 'stock_minimo', 'activo', 'estado_stock']
    list_filter = ['sucursal', 'activo']

@admin.register(MovimientoStock)
class MovimientoAdmin(admin.ModelAdmin):
    list_display = ['inventario', 'tipo', 'cantidad', 'usuario', 'fecha']
    list_filter = ['tipo']

@admin.register(AlertaStock)
class AlertaAdmin(admin.ModelAdmin):
    list_display = ['inventario', 'nivel', 'estado', 'creada_en']
    list_filter = ['estado', 'nivel']
