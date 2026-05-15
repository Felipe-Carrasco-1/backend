from django.contrib import admin
from .models import Producto, Categoria

admin.site.register(Categoria)

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'precio', 'categoria', 'activo']
    list_filter = ['activo', 'categoria']
    search_fields = ['nombre']
