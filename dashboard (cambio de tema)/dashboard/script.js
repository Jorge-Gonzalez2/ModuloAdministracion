
// DATOS DE PRUEBAS
var pedidos = [
    { id: 1, trabajador: "Ana Pérez",    fecha: "2026-11-23", productos: "Pollo al horno x2", porciones: 2, estado: "confirmado" },
    { id: 2, trabajador: "Luis Ramírez", fecha: "2026-11-23", productos: "Ensalada x1",       porciones: 1, estado: "cancelado" },
    { id: 3, trabajador: "María Torres", fecha: "2026-11-24", productos: "Pasta x1",          porciones: 1, estado: "confirmado" },
    { id: 4, trabajador: "Diego Castro", fecha: "2026-11-24", productos: "Pollo al horno x3", porciones: 3, estado: "confirmado" },
    { id: 5, trabajador: "Carla Soto",   fecha: "2026-11-24", productos: "Pasta x2",          porciones: 2, estado: "cancelado" }
]

// LISTA (cambia cuando se aplican filtros)
var pedidosFiltrados = pedidos.slice()


//  PAGINA PRINCIPAL
function iniciar() {
    cargarTema()
    cargarTabla()
    calcularIndicadores()
}


// FILTRAR PEDIDOS
function filtrarPedidos() {
    var fecha = document.getElementById("fecha").value
    var estado = document.getElementById("estado").value
    var trabajador = document.getElementById("trabajador").value.trim().toLowerCase()

    var resultado = []
    for (var i = 0; i < pedidos.length; i++) {
        var p = pedidos[i]
        var cumpleFecha = (fecha == "" || p.fecha == fecha)
        var cumpleEstado = (estado == "" || p.estado == estado)
        var cumpleTrabajador = (trabajador == "" || p.trabajador.toLowerCase().indexOf(trabajador) != -1)

        if (cumpleFecha && cumpleEstado && cumpleTrabajador) {
            resultado.push(p)
        }
    }

    pedidosFiltrados = resultado
    cargarTabla()
    calcularIndicadores()
}


// LIMPIAR FILTROS 
function limpiarFiltros() {
    document.getElementById("fecha").value = ""
    document.getElementById("estado").value = ""
    document.getElementById("trabajador").value = ""

    pedidosFiltrados = pedidos.slice()
    cargarTabla()
    calcularIndicadores()
}


// INDICADORES 
function calcularIndicadores() {
    var confirmados = 0
    var cancelados = 0
    var porciones = 0

    for (var i = 0; i < pedidosFiltrados.length; i++) {
        if (pedidosFiltrados[i].estado == "confirmado") {
            confirmados++
            porciones += pedidosFiltrados[i].porciones
        } else if (pedidosFiltrados[i].estado == "cancelado") {
            cancelados++
        }
    }

    document.getElementById("kpi-total").innerHTML = pedidosFiltrados.length
    document.getElementById("kpi-confirmados").innerHTML = confirmados
    document.getElementById("kpi-cancelados").innerHTML = cancelados
    document.getElementById("kpi-porciones").innerHTML = porciones
}


// CARGAR TABLA 
function cargarTabla() {
    var tbody = document.getElementById("tabla-body")

    if (pedidosFiltrados.length == 0) {
        tbody.innerHTML = "<tr><td colspan='6' class='text-center text-muted'>No se encontraron pedidos con estos filtros.</td></tr>"
        return
    }

    var html = ""
    for (var i = 0; i < pedidosFiltrados.length; i++) {
        var p = pedidosFiltrados[i]
        var partes = p.fecha.split("-")
        var fechaBonita = partes[2] + "/" + partes[1] + "/" + partes[0]
        var textoEstado = (p.estado == "confirmado") ? "Confirmado" : "Cancelado"

        html += "<tr>"
        html += "<td>" + p.id + "</td>"
        html += "<td>" + p.trabajador + "</td>"
        html += "<td>" + fechaBonita + "</td>"
        html += "<td>" + p.productos + "</td>"
        html += "<td>" + p.porciones + "</td>"
        html += "<td><span class='estado estado-" + p.estado + "'>" + textoEstado + "</span></td>"
        html += "</tr>"
    }
    tbody.innerHTML = html
}


//  EXPORTAR CSV (esto si lo pedi con la IA)
// Descarga los pedidos que se están mostrando. (En el proyecto final lo hará Django.)
function exportarCSV() {
    if (pedidosFiltrados.length == 0) {
        window.alert("No hay pedidos para exportar.")
        return
    }

    var csv = "N.º;Trabajador;Fecha de servicio;Productos;Porciones;Estado\n"
    for (var i = 0; i < pedidosFiltrados.length; i++) {
        var p = pedidosFiltrados[i]
        csv += p.id + ";" + p.trabajador + ";" + p.fecha + ";" + p.productos + ";" + p.porciones + ";" + p.estado + "\n"
    }

    var blob = new Blob(["\ufeff" + csv], { type: "text/csv;charset=utf-8;" })
    var enlace = document.createElement("a")
    enlace.href = URL.createObjectURL(blob)
    enlace.download = "pedidos.csv"
    enlace.click()
}


// TEMA CLARO / OSCURO
function aplicarTema(tema) {
    document.documentElement.setAttribute("data-bs-theme", tema)
    localStorage.setItem("tema", tema)

    var boton = document.getElementById("btn-tema")
    if (tema == "dark") {
        boton.innerHTML = " Modo claro"
    } else {
        boton.innerHTML = " Modo oscuro"
    }
}

// Al abrir la página: usa el tema guardado, o el del sistema si es la primera vez
function cargarTema() {
    var tema = localStorage.getItem("tema")
    if (!tema) {
        tema = window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"
    }
    aplicarTema(tema)
}

// Se ejecuta al hacer clic en el botón
function cambiarTema() {
    var actual = document.documentElement.getAttribute("data-bs-theme")
    if (actual == "dark") {
        aplicarTema("light")
    } else {
        aplicarTema("dark")
    }
}
