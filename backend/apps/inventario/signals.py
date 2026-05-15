from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from .models import Inventario, AlertaStock
from apps.productos.models import Producto


@receiver(post_save, sender=Producto)
def crear_inventario_automatico(sender, instance, created, **kwargs):
    """
    Cuando se crea un nuevo producto, si tiene una sucursal asignada,
    crea automáticamente el registro en el Inventario para esa sucursal.
    """
    if created and instance.sucursal:
        Inventario.objects.get_or_create(
            producto=instance,
            sucursal=instance.sucursal,
            defaults={'cantidad': 0, 'activo': True}
        )


@receiver(post_save, sender=Inventario)
def controlar_stock_automatico(sender, instance, **kwargs):
    """
    Al guardar un inventario:
    - Si cantidad <= 0: desactiva el producto en esa sucursal
    - Si cantidad <= stock_minimo: genera alerta (si no existe una pendiente)
    - Si cantidad > stock_minimo: resuelve alertas pendientes
    """
    # Desactivar si agotado
    if instance.cantidad <= 0 and instance.activo:
        Inventario.objects.filter(pk=instance.pk).update(activo=False)

    # Reactivar si se repone stock
    elif instance.cantidad > 0 and not instance.activo:
        Inventario.objects.filter(pk=instance.pk).update(activo=True)

    # Generar alerta de stock bajo
    if 0 < instance.cantidad <= instance.stock_minimo:
        AlertaStock.objects.get_or_create(
            inventario=instance,
            estado=AlertaStock.PENDIENTE,
            defaults={'nivel': 'BAJO'}
        )
    elif instance.cantidad == 0:
        AlertaStock.objects.get_or_create(
            inventario=instance,
            estado=AlertaStock.PENDIENTE,
            defaults={'nivel': 'AGOTADO'}
        )
    else:
        # Resolver alertas si hay stock suficiente
        AlertaStock.objects.filter(
            inventario=instance,
            estado=AlertaStock.PENDIENTE
        ).update(estado=AlertaStock.RESUELTA, resuelta_en=timezone.now())
