import csv
from collections import Counter

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import render

from .forms import FiltroPedidosForm
from .models import Historial, Pedido


def _solo_administracion(request):
    # En este prototipo, reservamos is_staff para cuentas administrativas.
    # Si crean cuentas de cocina con is_staff=True, deben cambiar a un grupo
    # o permiso específico para la administración.
    if not request.user.is_staff:
        raise PermissionDenied("Solo Administración puede consultar reportes.")


def _filtrar_pedidos(parametros):
    formulario = FiltroPedidosForm(parametros)
    pedidos = (
        Pedido.objects.select_related("usuario")
        .prefetch_related("detalles__producto")
        .order_by("-fecha_servicio", "-id")
    )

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


def _filas_de_pedidos(pedidos):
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
def dashboard(request):
    _solo_administracion(request)
    pedidos_qs, formulario = _filtrar_pedidos(request.GET)
    pedidos = list(pedidos_qs)
    filas = _filas_de_pedidos(pedidos)

    confirmados = [p for p in pedidos if p.estado == Pedido.Estado.CONFIRMADO]
    cancelados = sum(p.estado == Pedido.Estado.CANCELADO for p in pedidos)
    porciones = sum(
        detalle.cantidad
        for p in confirmados
        for detalle in p.detalles.all()
    )

    # Conservamos las dos visualizaciones del diseño de Carlos,
    # pero ahora calculadas desde pedidos persistidos.
    productos = Counter()
    for p in confirmados:
        for detalle in p.detalles.all():
            productos[detalle.producto.nombre] += detalle.cantidad
    top_productos = [
        {"nombre": nombre, "total": total}
        for nombre, total in productos.most_common(5)
    ]

    fechas = Counter(p.fecha_servicio for p in pedidos)
    ultimos_dias = sorted(fechas.items())[-7:]
    maximo = max((cantidad for _, cantidad in ultimos_dias), default=1)
    grafico = [
        {"fecha": fecha, "total": cantidad,
         "alto": round(cantidad / maximo * 130)}
        for fecha, cantidad in ultimos_dias
    ]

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
        },
        "top_productos": top_productos,
        "grafico": grafico,
    })


def _celda_segura_csv(valor):
    """Evita fórmulas peligrosas cuando el CSV se abre en una hoja de cálculo."""
    texto = str(valor)
    if texto.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + texto
    return texto


@login_required(login_url="usuarios:login")
def exportar_csv(request):
    _solo_administracion(request)
    pedidos, formulario = _filtrar_pedidos(request.GET)
    if not formulario.is_valid():
        return HttpResponseBadRequest("Filtros no válidos. Corrígelos antes de exportar.")

    filas = _filas_de_pedidos(pedidos)
    respuesta = HttpResponse(content_type="text/csv; charset=utf-8")
    respuesta["Content-Disposition"] = 'attachment; filename="pedidos_quicklunch.csv"'
    respuesta.write("\ufeff")  # Excel reconoce UTF-8 correctamente.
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
def auditoria(request):
    _solo_administracion(request)
    historial = Historial.objects.select_related("usuario").order_by("-fecha_hora")[:100]
    return render(request, "reportes/auditoria.html", {"historial": historial})
