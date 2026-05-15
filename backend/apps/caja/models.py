from django.db import models


class AperturaCaja(models.Model):
    ABIERTA = 'ABIERTA'
    CERRADA = 'CERRADA'
    ESTADO_CHOICES = [(ABIERTA, 'Abierta'), (CERRADA, 'Cerrada')]

    sucursal = models.ForeignKey('sucursales.Sucursal', on_delete=models.PROTECT, related_name='cajas')
    cajero = models.ForeignKey('accounts.Usuario', on_delete=models.SET_NULL, null=True, related_name='cajas')
    monto_inicial = models.DecimalField(max_digits=12, decimal_places=2)
    monto_final = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    monto_esperado = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    diferencia = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    estado = models.CharField(max_length=8, choices=ESTADO_CHOICES, default=ABIERTA)
    observacion_cierre = models.TextField(blank=True)
    apertura = models.DateTimeField(auto_now_add=True)
    cierre = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f'Caja {self.sucursal} - {self.apertura.strftime("%d/%m/%Y %H:%M")} [{self.estado}]'

    class Meta:
        verbose_name = 'Apertura de caja'
        verbose_name_plural = 'Aperturas de caja'
        ordering = ['-apertura']
