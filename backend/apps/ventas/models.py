from django.db import models


class Venta(models.Model):
    PENDIENTE = 'PENDIENTE'
    COMPLETADA = 'COMPLETADA'
    ANULADA = 'ANULADA'
    ESTADO_CHOICES = [(PENDIENTE, 'Pendiente'), (COMPLETADA, 'Completada'), (ANULADA, 'Anulada')]

    EFECTIVO = 'EFECTIVO'
    DEBITO = 'DEBITO'
    CREDITO = 'CREDITO'
    TARJETA = 'TARJETA'
    TRANSFERENCIA = 'TRANSFERENCIA'
    METODO_CHOICES = [
        (EFECTIVO, 'Efectivo'),
        (DEBITO, 'Débito'),
        (CREDITO, 'Crédito'),
        (TARJETA, 'Tarjeta'),
        (TRANSFERENCIA, 'Transferencia')
    ]

    sucursal = models.ForeignKey('sucursales.Sucursal', on_delete=models.PROTECT, related_name='ventas')
    cajero = models.ForeignKey('accounts.Usuario', on_delete=models.SET_NULL, null=True, related_name='ventas')
    caja = models.ForeignKey('caja.AperturaCaja', on_delete=models.SET_NULL, null=True, blank=True, related_name='ventas')
    estado = models.CharField(max_length=12, choices=ESTADO_CHOICES, default=COMPLETADA)
    metodo_pago = models.CharField(max_length=20, choices=METODO_CHOICES, default=EFECTIVO)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    monto_recibido = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    vuelto = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    nota = models.TextField(blank=True)
    referencia = models.CharField(max_length=100, blank=True, null=True)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Venta #{self.pk} - {self.sucursal} - ${self.total}'

    class Meta:
        verbose_name = 'Venta'
        verbose_name_plural = 'Ventas'
        ordering = ['-fecha']


class DetalleVenta(models.Model):
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey('productos.Producto', on_delete=models.PROTECT)
    cantidad = models.IntegerField()
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)

    def save(self, *args, **kwargs):
        self.subtotal = self.cantidad * self.precio_unitario
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = 'Detalle de venta'
        verbose_name_plural = 'Detalles de venta'
