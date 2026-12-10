"""Vistas del módulo D de QuickLunch: Administración y Reportabilidad.

Ofrece tres pantallas para usuarios administrativos (``is_staff``):

* ``dashboard``: pedidos filtrables, indicadores, productos más pedidos
  y gráfico de los últimos días.
* ``exportar_csv``: descarga de los pedidos filtrados en un archivo CSV.
* ``auditoria``: últimos registros de consultas y exportaciones.

Cada consulta al dashboard y cada exportación quedan registradas en el
modelo ``Historial``.
"""

import csv
from collections import Counter
from typing import Any

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q, QuerySet
from django.http import HttpRequest, HttpResponse, HttpResponseBadRequest, QueryDict
from django.shortcuts import render

from .forms import FiltroPedidosForm
from .models import Historial, Pedido

# Cantidad de productos que aparecen en el ranking "más pedidos".
CANTIDAD_TOP_PRODUCTOS = 5

# Cantidad máxima de días que muestra el gráfico de pedidos por día.
DIAS_EN_GRAFICO = 7

# Alto en píxeles de la barra más alta del gráfico (el contenedor mide 200 px).
ALTO_MAXIMO_BARRA_PX = 130

# Cantidad máxima de registros que muestra la pantalla de auditoría.
LIMITE_REGISTROS_AUDITORIA = 100

# Símbolos con los que Excel interpreta una celda como fórmula.
PREFIJOS_FORMULA_CSV = ("=", "+", "-", "@")


def _solo_administracion(request: HttpRequest) -> None:
    """Verifica que el usuario de la petición sea administrativo.

    Args:
        request: Petición HTTP con un usuario ya autenticado.

    Raises:
        PermissionDenied: Si el usuario no tiene ``is_staff``. Django
            responde con HTTP 403.
    """
    if not request.user.is_staff:
        raise PermissionDenied("Solo Administración puede consultar reportes.")


def _filtrar_pedidos(
    parametros: QueryDict,
) -> tuple[QuerySet[Pedido], FiltroPedidosForm]:
    """Busca los pedidos que cumplen los filtros recibidos.

    Args:
        parametros: Parámetros de la URL (``request.GET``). Se usan las
            claves ``fecha`` (AAAA-MM-DD), ``estado`` y ``trabajador``.
            Todas son opcionales.

    Returns:
        Una tupla ``(pedidos, formulario)``. ``pedidos`` viene ordenado del
        más reciente al más antiguo. Si algún filtro no es válido,
        ``pedidos`` está vacío. ``formulario`` sirve para mostrar los
        errores en pantalla.
    """
    formulario = FiltroPedidosForm(parametros)
    # select_related y prefetch_related traen usuario, detalles y productos
    # en pocas consultas, en vez de una consulta extra por cada pedido.
    pedidos = (
        Pedido.objects.select_related("usuario")
        .prefetch_related("detalles__producto")
        .order_by("-fecha_servicio", "-id")
    )

    # Con filtros inválidos se devuelve una lista vacía. Mostrar todos los
    # pedidos haría creer que el filtro se aplicó.
    if not formulario.is_valid():
        return pedidos.none(), formulario

    datos = formulario.cleaned_data
    if datos["fecha"]:
        pedidos = pedidos.filter(fecha_servicio=datos["fecha"])
    if datos["estado"]:
        pedidos = pedidos.filter(estado=datos["estado"])
    if datos["trabajador"]:
        texto = datos["trabajador"]
        pedidos = pedidos.filter(
            Q(usuario__username__icontains=texto)
            | Q(usuario__first_name__icontains=texto)
            | Q(usuario__last_name__icontains=texto)
        )

    return pedidos, formulario


def _filas_de_pedidos(pedidos: QuerySet[Pedido] | list[Pedido]) -> list[dict[str, Any]]:
    """Convierte pedidos en diccionarios simples para la tabla y el CSV.

    Args:
        pedidos: Pedidos con ``usuario`` y ``detalles__producto`` ya
            cargados (ver ``_filtrar_pedidos``).

    Returns:
        Una fila por pedido, con las claves ``id``, ``trabajador``,
        ``fecha``, ``productos`` (texto como "Pollo x3"), ``porciones``
        (suma de cantidades), ``estado`` y ``estado_texto``. Si el trabajador
        no tiene nombre, se usa su nombre de usuario.
    """
    filas = []
    for pedido in pedidos:
        detalles = list(pedido.detalles.all())
        filas.append({
            "id": pedido.id,
            "trabajador": pedido.usuario.get_full_name().strip() or pedido.usuario.username,
            "fecha": pedido.fecha_servicio,
            "productos": ", ".join(
                f"{detalle.producto.nombre} x{detalle.cantidad}"
                for detalle in detalles
            ) or "Sin productos",
            "porciones": sum(detalle.cantidad for detalle in detalles),
            "estado": pedido.estado,
            "estado_texto": pedido.get_estado_display(),
        })
    return filas


@login_required(login_url="usuarios:login")
def dashboard(request: HttpRequest) -> HttpResponse:
    """Muestra el panel de pedidos con filtros, indicadores y gráfico.

    Los indicadores de porciones y el ranking de productos consideran solo
    pedidos confirmados. El gráfico de barras cuenta los pedidos de cualquier
    estado que cumplan los filtros. ``pct_confirmados`` es el porcentaje
    (entero, de 0 a 100) de pedidos confirmados y alimenta el gráfico de dona.

    Args:
        request: Petición HTTP. Los filtros llegan en ``request.GET``.

    Returns:
        La página ``reportes/dashboard.html`` con los datos calculados.

    Raises:
        PermissionDenied: Si el usuario no es administrativo (HTTP 403).

    Efectos:
        Crea un registro de consulta en ``Historial``.
    """
    _solo_administracion(request)
    pedidos_qs, formulario = _filtrar_pedidos(request.GET)
    # Se convierte a lista para consultar la base una sola vez y reutilizar
    # los mismos pedidos en todos los cálculos siguientes.
    pedidos = list(pedidos_qs)
    filas = _filas_de_pedidos(pedidos)

    confirmados = [p for p in pedidos if p.estado == Pedido.Estado.CONFIRMADO]
    cancelados = sum(p.estado == Pedido.Estado.CANCELADO for p in pedidos)
    porciones = sum(detalle.cantidad for p in confirmados for detalle in p.detalles.all())

    productos: Counter[str] = Counter()
    for p in confirmados:
        for detalle in p.detalles.all():
            productos[detalle.producto.nombre] += detalle.cantidad
    top_productos = [
        {"nombre": nombre, "total": total}
        for nombre, total in productos.most_common(CANTIDAD_TOP_PRODUCTOS)
    ]

    fechas = Counter(p.fecha_servicio for p in pedidos)
    ultimos_dias = sorted(fechas.items())[-DIAS_EN_GRAFICO:]
    # default=1 evita dividir por cero cuando no hay pedidos.
    maximo = max((cantidad for _, cantidad in ultimos_dias), default=1)
    # La barra más alta mide ALTO_MAXIMO_BARRA_PX y las demás son proporcionales.
    grafico = [
        {"fecha": fecha, "total": cantidad,
         "alto": round(cantidad / maximo * ALTO_MAXIMO_BARRA_PX)}
        for fecha, cantidad in ultimos_dias
    ]

    # Porcentaje entero para el gráfico de dona. Sin pedidos vale 0 (la
    # plantilla muestra un aviso en vez del gráfico).
    pct_confirmados = round(len(confirmados) / len(filas) * 100) if filas else 0

    Historial.objects.create(
        usuario=request.user,
        entidad="Pedido",
        accion=Historial.Accion.CONSULTA,
        detalle=f"Consulta administrativa: {len(filas)} pedido(s).",
    )

    return render(request, "reportes/dashboard.html", {
        "formulario": formulario,
        "filas": filas,
        "indicadores": {
            "total": len(filas),
            "confirmados": len(confirmados),
            "cancelados": cancelados,
            "porciones": porciones,
            "pct_confirmados": pct_confirmados,
        },
        "top_productos": top_productos,
        "grafico": grafico,
    })


def _celda_segura_csv(valor: object) -> str:
    """Prepara un valor para escribirlo en una celda de CSV sin riesgo.

    Excel interpreta como fórmula un texto que empieza con ``=``, ``+``,
    ``-`` o ``@``. Para evitarlo, se le antepone un apóstrofo.

    Args:
        valor: Valor a escribir. Se convierte a texto con ``str``.

    Returns:
        El texto original, o el texto con ``'`` al inicio si (ignorando
        espacios a la izquierda) comienza con un símbolo de fórmula.
    """
    texto = str(valor)
    if texto.lstrip().startswith(PREFIJOS_FORMULA_CSV):
        return "'" + texto
    return texto


@login_required(login_url="usuarios:login")
def exportar_csv(request: HttpRequest) -> HttpResponse:
    """Descarga los pedidos filtrados como archivo CSV.

    Usa los mismos filtros que el dashboard, por lo que el archivo coincide
    con la tabla que ve el administrador.

    Args:
        request: Petición HTTP. Los filtros llegan en ``request.GET``.

    Returns:
        Un archivo ``pedidos_quicklunch.csv`` (UTF-8, separado por ``;``),
        o una respuesta HTTP 400 si los filtros no son válidos.

    Raises:
        PermissionDenied: Si el usuario no es administrativo (HTTP 403).

    Efectos:
        Crea un registro de exportación en ``Historial``.
    """
    _solo_administracion(request)
    pedidos, formulario = _filtrar_pedidos(request.GET)
    # Aquí sí se rechaza: exportar un archivo vacío por un filtro mal escrito
    # podría pasar inadvertido.
    if not formulario.is_valid():
        return HttpResponseBadRequest("Filtros no válidos. Corrígelos antes de exportar.")

    filas = _filas_de_pedidos(pedidos)
    respuesta = HttpResponse(content_type="text/csv; charset=utf-8")
    respuesta["Content-Disposition"] = 'attachment; filename="pedidos_quicklunch.csv"'
    # El BOM (﻿) le indica a Excel que el archivo es UTF-8. Sin él, las
    # tildes y la ñ se ven mal. Debe escribirse antes que cualquier fila.
    respuesta.write("﻿")
    # Se usa ";" porque Excel con configuración regional en español separa
    # las columnas con punto y coma.
    escritor = csv.writer(respuesta, delimiter=";")
    escritor.writerow(["N.º", "Trabajador", "Fecha de servicio", "Productos", "Porciones", "Estado"])
    for fila in filas:
        escritor.writerow([
            fila["id"], _celda_segura_csv(fila["trabajador"]),
            fila["fecha"].isoformat(), _celda_segura_csv(fila["productos"]),
            fila["porciones"], fila["estado_texto"],
        ])

    Historial.objects.create(
        usuario=request.user,
        entidad="Pedido",
        accion=Historial.Accion.EXPORTACION,
        detalle=f"CSV exportado: {len(filas)} pedido(s).",
    )
    return respuesta


@login_required(login_url="usuarios:login")
def auditoria(request: HttpRequest) -> HttpResponse:
    """Muestra los últimos registros de consultas y exportaciones.

    Args:
        request: Petición HTTP de un usuario autenticado.

    Returns:
        La página ``reportes/auditoria.html`` con los registros más
        recientes primero (máximo ``LIMITE_REGISTROS_AUDITORIA``).

    Raises:
        PermissionDenied: Si el usuario no es administrativo (HTTP 403).
    """
    _solo_administracion(request)
    historial = (
        Historial.objects.select_related("usuario")
        .order_by("-fecha_hora")[:LIMITE_REGISTROS_AUDITORIA]
    )
    return render(request, "reportes/auditoria.html", {"historial": historial})
