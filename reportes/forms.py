from django import forms
from .models import Pedido


class FiltroPedidosForm(forms.Form):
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
