from django.db import models


class Inventario(models.Model):
    producto = models.ForeignKey('productos.Producto', on_delete=models.CASCADE, related_name='inventarios')
    sucursal = models.ForeignKey('sucursales.Sucursal', on_delete=models.CASCADE, related_name='inventarios')
    cantidad = models.IntegerField(default=0)
    stock_minimo = models.IntegerField(default=5)
    activo = models.BooleanField(default=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('producto', 'sucursal')
        verbose_name = 'Inventario'
        verbose_name_plural = 'Inventarios'

    def __str__(self):
        return f'{self.producto.nombre} - {self.sucursal.nombre}: {self.cantidad}'

    @property
    def estado_stock(self):
        if self.cantidad <= 0:
            return 'AGOTADO'
        elif self.cantidad <= self.stock_minimo:
            return 'BAJO'
        return 'OK'


class MovimientoStock(models.Model):
    ENTRADA = 'ENTRADA'
    SALIDA = 'SALIDA'
    AJUSTE = 'AJUSTE'
    TIPO_CHOICES = [(ENTRADA, 'Entrada'), (SALIDA, 'Salida por venta'), (AJUSTE, 'Ajuste manual')]

    inventario = models.ForeignKey(Inventario, on_delete=models.CASCADE, related_name='movimientos')
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES)
    cantidad = models.IntegerField()
    cantidad_anterior = models.IntegerField()
    cantidad_posterior = models.IntegerField()
    motivo = models.CharField(max_length=200, blank=True)
    usuario = models.ForeignKey('accounts.Usuario', on_delete=models.SET_NULL, null=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Movimiento de stock'
        verbose_name_plural = 'Movimientos de stock'
        ordering = ['-fecha']


class AlertaStock(models.Model):
    PENDIENTE = 'PENDIENTE'
    RESUELTA = 'RESUELTA'
    ESTADO_CHOICES = [(PENDIENTE, 'Pendiente'), (RESUELTA, 'Resuelta')]

    inventario = models.ForeignKey(Inventario, on_delete=models.CASCADE, related_name='alertas')
    nivel = models.CharField(max_length=10, default='BAJO')
    estado = models.CharField(max_length=10, choices=ESTADO_CHOICES, default=PENDIENTE)
    creada_en = models.DateTimeField(auto_now_add=True)
    resuelta_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Alerta de stock'
        verbose_name_plural = 'Alertas de stock'
        ordering = ['-creada_en']
