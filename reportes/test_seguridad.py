"""Pruebas de seguridad del módulo de reportes.

Comprueban los controles de acceso, la protección de credenciales, las
consultas seguras y la configuración secreta. Se ejecutan con::

    python manage.py test reportes.test_seguridad --verbosity 2
"""

import importlib
import os
from datetime import date
from unittest.mock import patch

import config.settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ImproperlyConfigured
from django.db import IntegrityError, transaction
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from .models import Historial, Pedido, Producto

CLAVE_DE_PRUEBA = "ClaveSegura987!"


class ControlDeAccesoTests(TestCase):
    """Sesión, permisos y trazabilidad de los intentos no autorizados."""

    @classmethod
    def setUpTestData(cls) -> None:
        """Crea un administrador y un trabajador (datos ficticios)."""
        User = get_user_model()
        cls.admin = User.objects.create_user(
            username="admin_prueba", password=CLAVE_DE_PRUEBA, is_staff=True
        )
        cls.trabajador = User.objects.create_user(
            username="empleado_prueba", password=CLAVE_DE_PRUEBA
        )

    def test_credenciales_invalidas_no_inician_sesion(self) -> None:
        """Con la clave equivocada se vuelve al login sin abrir sesión."""
        response = self.client.post(
            reverse("usuarios:login"),
            {"username": "admin_prueba", "password": "clave-equivocada"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_acceso_denegado_queda_en_la_auditoria(self) -> None:
        """Un trabajador recibe 403 y su intento queda registrado."""
        self.client.force_login(self.trabajador)
        response = self.client.get(reverse("reportes:dashboard"))
        self.assertEqual(response.status_code, 403)
        registro = Historial.objects.get(
            accion=Historial.Accion.ACCESO_DENEGADO
        )
        self.assertEqual(registro.usuario, self.trabajador)
        self.assertIn(reverse("reportes:dashboard"), registro.detalle)

    def test_administrador_no_genera_accesos_denegados(self) -> None:
        """Un administrador entra sin dejar registros de acceso denegado."""
        self.client.force_login(self.admin)
        self.client.get(reverse("reportes:dashboard"))
        self.assertFalse(
            Historial.objects.filter(
                accion=Historial.Accion.ACCESO_DENEGADO
            ).exists()
        )

    def test_cierre_de_sesion_solo_acepta_post(self) -> None:
        """Cerrar sesión por GET da 405 (evita cerrarla desde un enlace)."""
        self.client.force_login(self.admin)
        response = self.client.get(reverse("usuarios:logout"))
        self.assertEqual(response.status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)


class CredencialesYConsultasTests(TestCase):
    """Contraseñas con hash, consultas seguras y reglas en la base."""

    @classmethod
    def setUpTestData(cls) -> None:
        """Crea un administrador y un pedido confirmado de ejemplo."""
        User = get_user_model()
        cls.admin = User.objects.create_user(
            username="admin_prueba", password=CLAVE_DE_PRUEBA, is_staff=True
        )
        Pedido.objects.create(
            usuario=cls.admin,
            fecha_servicio=date(2026, 11, 24),
            estado="confirmado",
        )

    def test_contrasena_se_guarda_con_hash(self) -> None:
        """La clave nunca queda en texto plano en la base de datos."""
        self.assertNotEqual(self.admin.password, CLAVE_DE_PRUEBA)
        self.assertNotIn(CLAVE_DE_PRUEBA, self.admin.password)
        self.assertTrue(self.admin.check_password(CLAVE_DE_PRUEBA))

    def test_filtro_con_inyeccion_sql_se_trata_como_texto(self) -> None:
        """``' OR '1'='1`` no devuelve todos los pedidos ni rompe la tabla."""
        self.client.force_login(self.admin)
        response = self.client.get(
            reverse("reportes:dashboard"), {"trabajador": "' OR '1'='1"}
        )
        self.assertEqual(response.status_code, 200)
        # Si la inyección funcionara, el total sería 1 (todos los pedidos).
        self.assertEqual(response.context["indicadores"]["total"], 0)
        self.assertEqual(Pedido.objects.count(), 1)

    def test_precio_negativo_se_rechaza_en_la_base_de_datos(self) -> None:
        """La regla vale aunque se guarde por fuera del formulario."""
        with self.assertRaises(IntegrityError), transaction.atomic():
            Producto.objects.create(nombre="Error", precio=-1)


class ConfiguracionSecretaTests(SimpleTestCase):
    """La clave secreta y el modo DEBUG vienen del entorno, no del código."""

    def _cargar_settings(self, entorno: dict[str, str]):
        """Recarga ``config.settings`` con un entorno controlado.

        Args:
            entorno: Variables de entorno que existirán durante la carga.

        Returns:
            El módulo ``config.settings`` recargado.

        Raises:
            ImproperlyConfigured: Si la configuración es insegura.
        """
        # Al terminar, se recarga con el entorno real para no afectar a
        # otras pruebas.
        self.addCleanup(importlib.reload, config.settings)
        with patch.dict(os.environ, entorno, clear=True):
            with patch("dotenv.load_dotenv"):
                return importlib.reload(config.settings)

    def test_sin_clave_secreta_y_sin_debug_falla(self) -> None:
        """Producción sin ``DJANGO_SECRET_KEY`` no arranca."""
        with self.assertRaises(ImproperlyConfigured):
            self._cargar_settings({})

    def test_la_clave_se_lee_del_entorno(self) -> None:
        """La clave configurada en el entorno es la que se usa."""
        cargado = self._cargar_settings(
            {"DJANGO_SECRET_KEY": "clave-de-prueba"}
        )
        self.assertEqual(cargado.SECRET_KEY, "clave-de-prueba")
        self.assertFalse(cargado.DEBUG)

    def test_debug_solo_se_activa_de_forma_explicita(self) -> None:
        """``DJANGO_DEBUG=True`` activa DEBUG; sin ella queda apagado."""
        cargado = self._cargar_settings(
            {"DJANGO_SECRET_KEY": "x", "DJANGO_DEBUG": "True"}
        )
        self.assertTrue(cargado.DEBUG)
