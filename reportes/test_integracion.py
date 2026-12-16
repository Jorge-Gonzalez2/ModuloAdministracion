"""Pruebas de integración del módulo de reportes.

Recorren las vistas completas (URL, permisos, base de datos y respuesta)
con un cliente de prueba de Django. Se ejecutan con::

    python manage.py test reportes.test_integracion --verbosity 2
"""

import csv
import io
from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import DetallePedido, Historial, Pedido, Producto
from .views import ALTO_MAXIMO_BARRA_PX


class ReportabilidadTests(TestCase):
    """Pruebas de dashboard, exportación CSV, permisos y auditoría.

    Datos de prueba (todos ficticios): un administrador, un trabajador sin
    permisos, y dos pedidos del 2026-11-24: uno confirmado de Ana (Pollo x3)
    y uno cancelado de Luis (Pasta x5).
    """

    @classmethod
    def setUpTestData(cls) -> None:
        """Crea usuarios, productos y pedidos una sola vez para la clase."""
        User = get_user_model()
        cls.admin = User.objects.create_user(
            username="admin_prueba", password="ClaveSegura987!", is_staff=True
        )
        cls.trabajador = User.objects.create_user(
            username="empleado_prueba", password="ClaveSegura987!"
        )
        cls.ana = User.objects.create_user(
            username="ana", first_name="Ana", last_name="Pérez"
        )
        cls.luis = User.objects.create_user(
            username="luis", first_name="Luis", last_name="Ramírez"
        )
        pollo = Producto.objects.create(nombre="Pollo", precio=4500)
        pasta = Producto.objects.create(nombre="Pasta", precio=4200)
        p1 = Pedido.objects.create(
            usuario=cls.ana,
            fecha_servicio=date(2026, 11, 24),
            estado="confirmado",
        )
        p2 = Pedido.objects.create(
            usuario=cls.luis,
            fecha_servicio=date(2026, 11, 24),
            estado="cancelado",
        )
        DetallePedido.objects.create(pedido=p1, producto=pollo, cantidad=3)
        DetallePedido.objects.create(pedido=p2, producto=pasta, cantidad=5)

    def test_filtros_y_porciones_excluyen_cancelados(self) -> None:
        """El dashboard filtrado muestra solo a Ana y cuenta 3 porciones."""
        self.client.force_login(self.admin)
        response = self.client.get(
            reverse("reportes:dashboard"),
            {"fecha": "2026-11-24", "estado": "confirmado"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["indicadores"]["total"], 1)
        self.assertEqual(response.context["indicadores"]["porciones"], 3)
        self.assertContains(response, "Ana Pérez")
        self.assertNotContains(response, "Luis Ramírez")

    def test_porcentaje_de_confirmados_para_la_dona(self) -> None:
        """Con un pedido confirmado y uno cancelado, el porcentaje es 50."""
        self.client.force_login(self.admin)
        response = self.client.get(
            reverse("reportes:dashboard"), {"fecha": "2026-11-24"}
        )
        self.assertEqual(response.context["indicadores"]["total"], 2)
        self.assertEqual(
            response.context["indicadores"]["pct_confirmados"], 50
        )

    def test_porcentaje_sin_pedidos_es_cero(self) -> None:
        """Sin pedidos que cumplan el filtro, el porcentaje es 0."""
        self.client.force_login(self.admin)
        response = self.client.get(
            reverse("reportes:dashboard"), {"fecha": "2000-01-01"}
        )
        self.assertEqual(response.context["indicadores"]["total"], 0)
        self.assertEqual(response.context["indicadores"]["pct_confirmados"], 0)

    def test_grafico_diario_separa_estados_y_porciones(self) -> None:
        """Un día con un pedido confirmado y uno cancelado se resume bien."""
        self.client.force_login(self.admin)
        response = self.client.get(
            reverse("reportes:dashboard"), {"fecha": "2026-11-24"}
        )
        grafico = response.context["grafico"]
        self.assertEqual(len(grafico), 1)
        dia = grafico[0]
        self.assertEqual(dia["fecha"], date(2026, 11, 24))
        self.assertEqual(
            (
                dia["total"],
                dia["confirmados"],
                dia["cancelados"],
                dia["porciones"],
            ),
            (2, 1, 1, 3),
        )
        # Es el único día, así que su barra mide el alto máximo.
        self.assertEqual(dia["alto"], ALTO_MAXIMO_BARRA_PX)

    def test_grafico_solo_cancelados_no_divide_por_cero(self) -> None:
        """Si no hay porciones confirmadas, la barra mide 0 y no hay error."""
        self.client.force_login(self.admin)
        response = self.client.get(
            reverse("reportes:dashboard"), {"estado": "cancelado"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["grafico"][0]["porciones"], 0)
        self.assertEqual(response.context["grafico"][0]["alto"], 0)
        self.assertEqual(
            response.context["indicadores"]["pct_cancelados"], 100
        )

    def test_top_productos_incluye_porcentaje_de_barra(self) -> None:
        """El producto más pedido de los confirmados vale 100 en ``pct``."""
        self.client.force_login(self.admin)
        response = self.client.get(reverse("reportes:dashboard"))
        self.assertEqual(
            response.context["top_productos"],
            [{"nombre": "Pollo", "total": 3, "pct": 100}],
        )

    def test_actividad_reciente_muestra_solo_lo_anterior(self) -> None:
        """La primera consulta no ve actividad; la segunda ve la primera."""
        self.client.force_login(self.admin)
        primera = self.client.get(reverse("reportes:dashboard"))
        self.assertEqual(primera.context["actividad"], [])
        segunda = self.client.get(reverse("reportes:dashboard"))
        self.assertEqual(len(segunda.context["actividad"]), 1)

    def test_csv_respeta_filtros_y_coincide_con_tabla(self) -> None:
        """El CSV filtrado trae el encabezado y solo el pedido de Ana."""
        self.client.force_login(self.admin)
        response = self.client.get(
            reverse("reportes:exportar_csv"), {"estado": "confirmado"}
        )
        self.assertEqual(response.status_code, 200)
        # utf-8-sig quita el BOM que la vista escribe al inicio del archivo.
        texto = response.content.decode("utf-8-sig")
        filas = list(csv.reader(io.StringIO(texto), delimiter=";"))
        self.assertEqual(len(filas), 2)  # encabezado + un pedido
        self.assertIn("Ana Pérez", filas[1])
        self.assertNotIn("Luis Ramírez", texto)

    def test_acceso_denegado_sin_rol_administrativo(self) -> None:
        """Un trabajador sin ``is_staff`` recibe 403 en las tres pantallas."""
        self.client.force_login(self.trabajador)
        self.assertEqual(
            self.client.get(reverse("reportes:dashboard")).status_code, 403
        )
        self.assertEqual(
            self.client.get(reverse("reportes:exportar_csv")).status_code, 403
        )
        self.assertEqual(
            self.client.get(reverse("reportes:auditoria")).status_code, 403
        )

    def test_auditoria_registra_consulta_y_exportacion(self) -> None:
        """Consultar y exportar dejan un registro en ``Historial`` cada uno."""
        self.client.force_login(self.admin)
        self.client.get(reverse("reportes:dashboard"))
        self.client.get(reverse("reportes:exportar_csv"))
        self.assertTrue(
            Historial.objects.filter(
                accion="consulta", usuario=self.admin
            ).exists()
        )
        self.assertTrue(
            Historial.objects.filter(
                accion="exportacion", usuario=self.admin
            ).exists()
        )

    def test_csv_rechaza_filtros_invalidos(self) -> None:
        """Una fecha mal escrita da HTTP 400 y no registra exportación."""
        self.client.force_login(self.admin)
        response = self.client.get(
            reverse("reportes:exportar_csv"), {"fecha": "24-11-2026"}
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(
            Historial.objects.filter(accion="exportacion").exists()
        )

    def test_dashboard_sin_sesion_redirige_al_login(self) -> None:
        """Sin iniciar sesión, el dashboard redirige a la pantalla de login."""
        url = reverse("reportes:dashboard")
        response = self.client.get(url)
        # Django agrega ?next=<ruta> para volver al dashboard tras el login.
        self.assertRedirects(
            response,
            f"{reverse('usuarios:login')}?next={url}",
            fetch_redirect_response=False,
        )
