import csv
import io
from datetime import date
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import DetallePedido, Historial, Pedido, Producto


class ReportabilidadTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.admin = User.objects.create_user(username="admin_prueba", password="ClaveSegura987!", is_staff=True)
        cls.trabajador = User.objects.create_user(username="empleado_prueba", password="ClaveSegura987!")
        cls.ana = User.objects.create_user(username="ana", first_name="Ana", last_name="Pérez")
        cls.luis = User.objects.create_user(username="luis", first_name="Luis", last_name="Ramírez")
        pollo = Producto.objects.create(nombre="Pollo", precio=4500)
        pasta = Producto.objects.create(nombre="Pasta", precio=4200)
        p1 = Pedido.objects.create(usuario=cls.ana, fecha_servicio=date(2026, 11, 24), estado="confirmado")
        p2 = Pedido.objects.create(usuario=cls.luis, fecha_servicio=date(2026, 11, 24), estado="cancelado")
        DetallePedido.objects.create(pedido=p1, producto=pollo, cantidad=3)
        DetallePedido.objects.create(pedido=p2, producto=pasta, cantidad=5)

    def test_filtros_y_porciones_excluyen_cancelados(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("reportes:dashboard"), {"fecha": "2026-11-24", "estado": "confirmado"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["indicadores"]["total"], 1)
        self.assertEqual(response.context["indicadores"]["porciones"], 3)
        self.assertContains(response, "Ana Pérez")
        self.assertNotContains(response, "Luis Ramírez")

    def test_csv_respeta_filtros_y_coincide_con_tabla(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("reportes:exportar_csv"), {"estado": "confirmado"})
        self.assertEqual(response.status_code, 200)
        texto = response.content.decode("utf-8-sig")
        filas = list(csv.reader(io.StringIO(texto), delimiter=";"))
        self.assertEqual(len(filas), 2)  # cabecera + un pedido
        self.assertIn("Ana Pérez", filas[1])
        self.assertNotIn("Luis Ramírez", texto)

    def test_acceso_denegado_sin_rol_administrativo(self):
        self.client.force_login(self.trabajador)
        self.assertEqual(self.client.get(reverse("reportes:dashboard")).status_code, 403)
        self.assertEqual(self.client.get(reverse("reportes:exportar_csv")).status_code, 403)
        self.assertEqual(self.client.get(reverse("reportes:auditoria")).status_code, 403)

    def test_auditoria_registra_consulta_y_exportacion(self):
        self.client.force_login(self.admin)
        self.client.get(reverse("reportes:dashboard"))
        self.client.get(reverse("reportes:exportar_csv"))
        self.assertTrue(Historial.objects.filter(accion="consulta", usuario=self.admin).exists())
        self.assertTrue(Historial.objects.filter(accion="exportacion", usuario=self.admin).exists())
