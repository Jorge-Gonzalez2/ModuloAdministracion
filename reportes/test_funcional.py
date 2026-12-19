"""Pruebas funcionales del módulo de reportes.

Simulan lo que hace una persona usuaria: iniciar y cerrar sesión, filtrar,
consultar sin resultados y revisar la auditoría. Se ejecutan con::

    python manage.py test reportes.test_funcional --verbosity 2
"""

from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import DetallePedido, Historial, Pedido, Producto

CLAVE_DE_PRUEBA = "ClaveSegura987!"


class FlujoDeUsuarioTests(TestCase):
    """Recorridos completos con datos ficticios.

    Hay tres pedidos: Ana confirmado (24-11), Ana cancelado (25-11) y Luis
    confirmado (24-11).
    """

    @classmethod
    def setUpTestData(cls) -> None:
        """Crea un administrador, dos trabajadores y tres pedidos."""
        User = get_user_model()
        cls.admin = User.objects.create_user(
            username="admin_prueba", password=CLAVE_DE_PRUEBA, is_staff=True
        )
        cls.trabajador = User.objects.create_user(
            username="empleado_prueba", password=CLAVE_DE_PRUEBA
        )
        ana = User.objects.create_user(username="ana", first_name="Ana")
        luis = User.objects.create_user(username="luis", first_name="Luis")
        pollo = Producto.objects.create(nombre="Pollo", precio=4500)
        for usuario, dia, estado in [
            (ana, 24, "confirmado"),
            (ana, 25, "cancelado"),
            (luis, 24, "confirmado"),
        ]:
            pedido = Pedido.objects.create(
                usuario=usuario,
                fecha_servicio=date(2026, 11, dia),
                estado=estado,
            )
            DetallePedido.objects.create(
                pedido=pedido, producto=pollo, cantidad=2
            )

    def test_inicio_de_sesion_valido_lleva_al_panel(self) -> None:
        """Con credenciales correctas se entra al dashboard."""
        response = self.client.post(
            reverse("usuarios:login"),
            {"username": "admin_prueba", "password": CLAVE_DE_PRUEBA},
        )
        self.assertRedirects(
            response,
            reverse("reportes:dashboard"),
            fetch_redirect_response=False,
        )

    def test_cierre_de_sesion_bloquea_el_panel(self) -> None:
        """Tras cerrar sesión, el dashboard vuelve a pedir el login."""
        self.client.force_login(self.admin)
        self.client.post(reverse("usuarios:logout"))
        response = self.client.get(reverse("reportes:dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_filtros_combinados_fecha_estado_y_trabajador(self) -> None:
        """Los tres filtros juntos dejan solo el pedido de Ana del día 24."""
        self.client.force_login(self.admin)
        response = self.client.get(
            reverse("reportes:dashboard"),
            {
                "fecha": "2026-11-24",
                "estado": "confirmado",
                "trabajador": "ana",
            },
        )
        self.assertEqual(response.context["indicadores"]["total"], 1)
        self.assertEqual(response.context["filas"][0]["trabajador"], "Ana")

    def test_consulta_sin_resultados_no_falla(self) -> None:
        """Una fecha sin pedidos da la pantalla con total 0."""
        self.client.force_login(self.admin)
        response = self.client.get(
            reverse("reportes:dashboard"), {"fecha": "2026-01-01"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["indicadores"]["total"], 0)
        self.assertEqual(response.context["filas"], [])

    def test_auditoria_muestra_los_accesos_denegados(self) -> None:
        """El administrador ve en la auditoría el intento de un trabajador."""
        self.client.force_login(self.trabajador)
        self.client.get(reverse("reportes:dashboard"))  # 403 y se registra
        self.client.force_login(self.admin)
        response = self.client.get(reverse("reportes:auditoria"))
        self.assertContains(response, "Acceso denegado")
        self.assertContains(response, "empleado_prueba")
        self.assertEqual(Historial.objects.count(), 1)
