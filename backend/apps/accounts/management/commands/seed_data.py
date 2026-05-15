from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from apps.accounts.models import Usuario, Rol
from apps.sucursales.models import Sucursal
from apps.productos.models import Categoria, Producto
from apps.inventario.models import Inventario


class Command(BaseCommand):
    help = 'Carga datos iniciales de prueba'

    def handle(self, *args, **kwargs):
        self.stdout.write('Creando roles...')
        rol_admin, _ = Rol.objects.get_or_create(nombre='ADMIN')
        rol_cajero, _ = Rol.objects.get_or_create(nombre='CAJERO')
        rol_stock, _ = Rol.objects.get_or_create(nombre='STOCK')

        self.stdout.write('Creando sucursales...')
        suc_centro, _ = Sucursal.objects.get_or_create(
            nombre='Cafetería Centro',
            defaults={'direccion': 'Av. Principal 100', 'telefono': '22000001'}
        )
        suc_sur, _ = Sucursal.objects.get_or_create(
            nombre='Cafetería Sur',
            defaults={'direccion': 'Calle Sur 200', 'telefono': '22000002'}
        )

        self.stdout.write('Creando usuarios...')
        if not Usuario.objects.filter(username='admin').exists():
            Usuario.objects.create(
                username='admin', first_name='Admin', last_name='Sistema',
                email='admin@cafeteria.cl', rol=rol_admin,
                password=make_password('admin123'), is_staff=True, is_superuser=True
            )
        if not Usuario.objects.filter(username='cajero1').exists():
            Usuario.objects.create(
                username='cajero1', first_name='Juan', last_name='Pérez',
                email='cajero1@cafeteria.cl', rol=rol_cajero, sucursal=suc_centro,
                password=make_password('cajero123')
            )
        if not Usuario.objects.filter(username='cajero2').exists():
            Usuario.objects.create(
                username='cajero2', first_name='María', last_name='González',
                email='cajero2@cafeteria.cl', rol=rol_cajero, sucursal=suc_sur,
                password=make_password('cajero123')
            )
        if not Usuario.objects.filter(username='stock1').exists():
            Usuario.objects.create(
                username='stock1', first_name='Carlos', last_name='Rojas',
                email='stock1@cafeteria.cl', rol=rol_stock, sucursal=suc_centro,
                password=make_password('stock123')
            )

        self.stdout.write('Creando categorías y productos...')
        cat_cafe, _ = Categoria.objects.get_or_create(nombre='Café y bebidas calientes')
        cat_frio, _ = Categoria.objects.get_or_create(nombre='Bebidas frías')
        cat_comida, _ = Categoria.objects.get_or_create(nombre='Comida')
        cat_pasteleria, _ = Categoria.objects.get_or_create(nombre='Pastelería')

        productos_data = [
            ('Espresso', 1500, cat_cafe),
            ('Café Americano', 1800, cat_cafe),
            ('Cappuccino', 2200, cat_cafe),
            ('Latte', 2500, cat_cafe),
            ('Té negro', 1200, cat_cafe),
            ('Jugo de naranja', 1800, cat_frio),
            ('Agua mineral', 800, cat_frio),
            ('Bebida en lata', 1200, cat_frio),
            ('Sándwich de jamón', 3500, cat_comida),
            ('Empanada de queso', 1500, cat_comida),
            ('Tostadas con palta', 2800, cat_comida),
            ('Croissant', 1800, cat_pasteleria),
            ('Muffin de arándanos', 2000, cat_pasteleria),
            ('Brownie', 2200, cat_pasteleria),
        ]

        productos = []
        for nombre, precio, cat in productos_data:
            p, _ = Producto.objects.get_or_create(
                nombre=nombre,
                defaults={'precio': precio, 'categoria': cat}
            )
            productos.append(p)

        self.stdout.write('Creando inventario por sucursal...')
        for sucursal in [suc_centro, suc_sur]:
            for i, producto in enumerate(productos):
                cantidad = 20 if i % 3 != 0 else 3  # algunos con stock bajo
                Inventario.objects.get_or_create(
                    producto=producto,
                    sucursal=sucursal,
                    defaults={'cantidad': cantidad, 'stock_minimo': 5}
                )

        self.stdout.write(self.style.SUCCESS(
            '\n✅ Datos de prueba creados exitosamente.\n'
            'Usuarios: admin/admin123 | cajero1/cajero123 | cajero2/cajero123 | stock1/stock123'
        ))
