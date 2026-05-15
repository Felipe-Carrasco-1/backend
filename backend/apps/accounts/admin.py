from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, Rol

admin.site.register(Rol)

@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ['username', 'first_name', 'last_name', 'rol', 'sucursal', 'activo']
    list_filter = ['rol', 'sucursal', 'activo']
    fieldsets = UserAdmin.fieldsets + (
        ('Cafetería', {'fields': ('rol', 'sucursal', 'activo')}),
    )
