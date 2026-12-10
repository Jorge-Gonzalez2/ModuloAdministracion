"""Formularios del módulo D de QuickLunch."""

from django import forms

from .models import Pedido


class FiltroPedidosForm(forms.Form):
    """Filtros del dashboard y de la exportación CSV.

    Todos los campos son opcionales. Un campo vacío significa "sin filtro".

    Attributes:
        fecha: Fecha de servicio, en formato AAAA-MM-DD.
        estado: Estado del pedido (``confirmado`` o ``cancelado``).
        trabajador: Texto que se busca en el usuario, nombre o apellido
            del trabajador. Máximo 100 caracteres.
    """

    fecha = forms.DateField(
        required=False,
        label="Fecha de servicio",
        input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
    )
    estado = forms.ChoiceField(
        required=False,
        choices=[("", "Todos"), *Pedido.Estado.choices],
        label="Estado",
    )
    trabajador = forms.CharField(
        required=False,
        max_length=100,
        label="Trabajador",
        widget=forms.TextInput(attrs={"placeholder": "Nombre o usuario"}),
    )
