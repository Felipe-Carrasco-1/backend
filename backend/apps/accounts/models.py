from django.contrib.auth.models import AbstractUser
from django.db import models


class Rol(models.Model):
    ADMIN = 'ADMIN'
    CAJERO = 'CAJERO'
    STOCK = 'STOCK'
    OPCIONES = [(ADMIN, 'Administrador'), (CAJERO, 'Cajero'), (STOCK, 'Control de Stock')]

    nombre = models.CharField(max_length=20, choices=OPCIONES, unique=True)

    def __str__(self):
        return self.get_nombre_display()

    class Meta:
        verbose_name = 'Rol'
        verbose_name_plural = 'Roles'


class Usuario(AbstractUser):
    rol = models.ForeignKey(Rol, on_delete=models.SET_NULL, null=True, blank=True, related_name='usuarios')
    sucursal = models.ForeignKey(
        'sucursales.Sucursal', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='usuarios'
    )
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.username} ({self.rol})'

    @property
    def es_admin(self):
        return self.rol and self.rol.nombre == Rol.ADMIN

    @property
    def es_cajero(self):
        return self.rol and self.rol.nombre == Rol.CAJERO

    @property
    def es_stock(self):
        return self.rol and self.rol.nombre == Rol.STOCK

    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
