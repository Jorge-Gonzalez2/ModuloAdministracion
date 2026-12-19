"""Modelos de datos del módulo D de QuickLunch.

Define los productos del menú, los pedidos de los trabajadores con sus
detalles, y el historial de auditoría de consultas y exportaciones.
"""

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Producto(models.Model):
    """Producto que se puede pedir en el casino.

    Attributes:
        nombre: Nombre único del producto.
        precio: Precio en pesos. No puede ser negativo.
        activo: Indica si el producto sigue disponible.
    """

    nombre = models.CharField(max_length=100, unique=True)
    precio = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ["nombre"]
        constraints = [
            # Además del validador de Django, la base de datos impide
            # precios negativos aunque se guarde por fuera del formulario.
            models.CheckConstraint(
                condition=models.Q(precio__gte=0),
                name="producto_precio_no_negativo",
            )
        ]

    def __str__(self) -> str:
        """Devuelve el nombre del producto."""
        return self.nombre


class Pedido(models.Model):
    """Pedido de almuerzo de un trabajador para una fecha de servicio.

    Attributes:
        usuario: Trabajador que hizo el pedido. No se puede borrar un
            usuario que tenga pedidos.
        fecha_servicio: Día en que se sirve el almuerzo.
        fecha_hora_creacion: Momento en que se creó el pedido (automático).
        estado: ``confirmado`` (valor por defecto) o ``cancelado``.
    """

    class Estado(models.TextChoices):
        """Estados posibles de un pedido."""

        CONFIRMADO = "confirmado", "Confirmado"
        CANCELADO = "cancelado", "Cancelado"

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="pedidos",
    )

    fecha_servicio = models.DateField()

    fecha_hora_creacion = models.DateTimeField(auto_now_add=True)

    estado = models.CharField(
        max_length=20, choices=Estado.choices, default=Estado.CONFIRMADO
    )

    class Meta:
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"
        ordering = ["-fecha_servicio", "-fecha_hora_creacion"]
        indexes = [
            # El dashboard filtra casi siempre por fecha y estado.
            models.Index(
                fields=["fecha_servicio", "estado"],
                name="pedido_fecha_estado_idx",
            )
        ]

    def __str__(self) -> str:
        """Devuelve un texto como ``Pedido #3 - ana``."""
        return f"Pedido #{self.id} - {self.usuario.username}"


class DetallePedido(models.Model):
    """Línea de un pedido: un producto y su cantidad.

    Attributes:
        pedido: Pedido al que pertenece. Si se borra el pedido, se borran
            sus detalles.
        producto: Producto pedido. No se puede borrar un producto que ya
            tiene pedidos.
        cantidad: Número de porciones. Mínimo 1.
    """

    pedido = models.ForeignKey(
        Pedido, on_delete=models.CASCADE, related_name="detalles"
    )
    producto = models.ForeignKey(
        Producto, on_delete=models.PROTECT, related_name="detalles_pedido"
    )
    cantidad = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        verbose_name = "Detalle de pedido"
        verbose_name_plural = "Detalles de pedidos"
        constraints = [
            # Un mismo producto no puede repetirse dentro de un pedido.
            models.UniqueConstraint(
                fields=["pedido", "producto"], name="detalle_producto_unico"
            ),
            models.CheckConstraint(
                condition=models.Q(cantidad__gte=1),
                name="detalle_cantidad_positiva",
            ),
        ]

    def __str__(self) -> str:
        """Devuelve un texto como ``Pollo x3``."""
        return f"{self.producto.nombre} x{self.cantidad}"


class Historial(models.Model):
    """Registro de auditoría de una acción hecha en el módulo de reportes.

    Attributes:
        usuario: Administrador que realizó la acción.
        entidad: Tipo de dato consultado (por defecto ``Pedido``).
        accion: ``consulta``, ``exportacion`` o ``acceso_denegado``.
        fecha_hora: Momento de la acción (automático).
        detalle: Texto libre, por ejemplo la cantidad de pedidos.
    """

    class Accion(models.TextChoices):
        """Acciones que quedan registradas."""

        CONSULTA = "consulta", "Consulta de reporte"
        EXPORTACION = "exportacion", "Exportación CSV"
        ACCESO_DENEGADO = "acceso_denegado", "Acceso denegado"

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="historial_reportes",
    )
    entidad = models.CharField(max_length=50, default="Pedido")
    accion = models.CharField(max_length=20, choices=Accion.choices)
    fecha_hora = models.DateTimeField(auto_now_add=True)
    detalle = models.TextField(blank=True)

    class Meta:
        verbose_name = "Registro de auditoría"
        verbose_name_plural = "Registros de auditoría"
        ordering = ["-fecha_hora"]

    def __str__(self) -> str:
        """Devuelve un texto como ``admin - Consulta de reporte``."""
        return f"{self.usuario.username} - {self.get_accion_display()}"
