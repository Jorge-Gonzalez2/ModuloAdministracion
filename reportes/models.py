
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator


# ==========================================
# MODELO PRODUCTO
# ==========================================

class Producto(models.Model):
    nombre = models.CharField(
        max_length=100,
        unique=True
    )

    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )

    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ["nombre"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(precio__gte=0),
                name="producto_precio_no_negativo"
            )
        ]

    def __str__(self):
        return self.nombre


# ==========================================
# MODELO PEDIDO
# ==========================================

class Pedido(models.Model):

    class Estado(models.TextChoices):
        CONFIRMADO = "confirmado", "Confirmado"
        CANCELADO = "cancelado", "Cancelado"

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="pedidos"
    )

    fecha_servicio = models.DateField()

    fecha_hora_creacion = models.DateTimeField(
        auto_now_add=True
    )

    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.CONFIRMADO
    )

    class Meta:
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"
        ordering = ["-fecha_servicio", "-fecha_hora_creacion"]
        indexes = [
            models.Index(
                fields=["fecha_servicio", "estado"],
                name="pedido_fecha_estado_idx"
            )
        ]

    def __str__(self):
        return f"Pedido #{self.id} - {self.usuario.username}"


# ==========================================
# MODELO DETALLE PEDIDO
# ==========================================

class DetallePedido(models.Model):

    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name="detalles"
    )

    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name="detalles_pedido"
    )

    cantidad = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    class Meta:
        verbose_name = "Detalle de pedido"
        verbose_name_plural = "Detalles de pedidos"
        constraints = [
            models.UniqueConstraint(
                fields=["pedido", "producto"],
                name="detalle_producto_unico"
            ),
            models.CheckConstraint(
                condition=models.Q(cantidad__gte=1),
                name="detalle_cantidad_positiva"
            )
        ]

    def __str__(self):
        return f"{self.producto.nombre} x{self.cantidad}"


# ==========================================
# MODELO HISTORIAL / AUDITORÍA
# ==========================================

class Historial(models.Model):

    class Accion(models.TextChoices):
        CONSULTA = "consulta", "Consulta de reporte"
        EXPORTACION = "exportacion", "Exportación CSV"

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="historial_reportes"
    )

    entidad = models.CharField(
        max_length=50,
        default="Pedido"
    )

    accion = models.CharField(
        max_length=20,
        choices=Accion.choices
    )

    fecha_hora = models.DateTimeField(
        auto_now_add=True
    )

    detalle = models.TextField(
        blank=True
    )

    class Meta:
        verbose_name = "Registro de auditoría"
        verbose_name_plural = "Registros de auditoría"
        ordering = ["-fecha_hora"]

    def __str__(self):
        return f"{self.usuario.username} - {self.get_accion_display()}"
