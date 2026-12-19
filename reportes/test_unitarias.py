"""Pruebas unitarias del módulo de reportes.

Verifican el contrato de funciones y formularios por separado, con casos
habituales, límites e inválidos. No usan base de datos. Se ejecutan con::

    python manage.py test reportes.test_unitarias --verbosity 2
"""

from datetime import date

from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.test import RequestFactory, SimpleTestCase

from .forms import FiltroPedidosForm
from .views import _celda_segura_csv, _solo_administracion


class CeldaSeguraCsvTests(SimpleTestCase):
    """Contrato de ``_celda_segura_csv``: neutraliza fórmulas de Excel."""

    def test_texto_habitual_no_cambia(self) -> None:
        """Un nombre normal, un texto vacío y un número se devuelven igual."""
        self.assertEqual(_celda_segura_csv("Juan"), "Juan")
        self.assertEqual(_celda_segura_csv(""), "")
        self.assertEqual(_celda_segura_csv(5), "5")

    def test_simbolos_de_formula_reciben_apostrofo(self) -> None:
        """Texto que empieza con ``= + - @`` se marca con un apóstrofo."""
        for peligroso in ("=SUMA(A1)", "+1", "-1", "@usuario"):
            with self.subTest(valor=peligroso):
                self.assertEqual(_celda_segura_csv(peligroso), "'" + peligroso)

    def test_limite_espacios_antes_del_simbolo(self) -> None:
        """Los espacios al inicio no esconden la fórmula."""
        self.assertEqual(_celda_segura_csv("  =1+1"), "'  =1+1")


class SoloAdministracionTests(SimpleTestCase):
    """Contrato de ``_solo_administracion``: solo pasa el personal staff."""

    def setUp(self) -> None:
        """Prepara una fábrica de peticiones y la clase de usuario."""
        self.factory = RequestFactory()
        self.User = get_user_model()

    def test_staff_puede_continuar(self) -> None:
        """Con ``is_staff=True`` la función no lanza error (devuelve None)."""
        request = self.factory.get("/reportes/")
        request.user = self.User(username="admin", is_staff=True)
        with patch("reportes.views.Historial") as historial:
            self.assertIsNone(_solo_administracion(request))
        historial.objects.create.assert_not_called()

    def test_usuario_sin_staff_recibe_permission_denied(self) -> None:
        """Con ``is_staff=False`` se lanza ``PermissionDenied`` (HTTP 403)."""
        request = self.factory.get("/reportes/")
        request.user = self.User(username="trabajador", is_staff=False)
        with patch("reportes.views.Historial") as historial:
            with self.assertRaises(PermissionDenied):
                _solo_administracion(request)
        # Efecto: antes de rechazar, deja constancia del intento.
        historial.objects.create.assert_called_once()


class FiltroPedidosFormTests(SimpleTestCase):
    """Contrato de ``FiltroPedidosForm``: filtros opcionales y validados."""

    def test_sin_filtros_es_valido(self) -> None:
        """Con todos los campos vacíos el formulario es válido."""
        self.assertTrue(FiltroPedidosForm({}).is_valid())

    def test_filtros_habituales_se_limpian(self) -> None:
        """Una fecha AAAA-MM-DD y un estado conocido son válidos."""
        formulario = FiltroPedidosForm(
            {
                "fecha": "2026-11-24",
                "estado": "confirmado",
                "trabajador": "ana",
            }
        )
        self.assertTrue(formulario.is_valid())
        self.assertEqual(formulario.cleaned_data["fecha"], date(2026, 11, 24))

    def test_valores_invalidos_se_rechazan(self) -> None:
        """Fecha con otro formato, estado desconocido o texto largo fallan."""
        casos = (
            {"fecha": "24-11-2026"},
            {"estado": "entregado"},
            {"trabajador": "a" * 101},
        )
        for datos in casos:
            with self.subTest(datos=datos):
                self.assertFalse(FiltroPedidosForm(datos).is_valid())

    def test_limite_de_largo_del_trabajador(self) -> None:
        """Un texto de exactamente 100 caracteres sí es válido."""
        self.assertTrue(
            FiltroPedidosForm({"trabajador": "a" * 100}).is_valid()
        )
