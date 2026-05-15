from django.db import models


class Sucursal(models.Model):
    nombre = models.CharField(max_length=100)
    direccion = models.CharField(max_length=200)
    telefono = models.CharField(max_length=20, blank=True)
    activa = models.BooleanField(default=True)
    latitud = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True,
                                  help_text='Latitud GPS de la sucursal (ej: -35.8454120)')
    longitud = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True,
                                   help_text='Longitud GPS de la sucursal (ej: -71.5979350)')
    creada_en = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = 'Sucursal'
        verbose_name_plural = 'Sucursales'
