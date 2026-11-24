/* Únicamente datos ficticios para ver el diseño. Sustituir por registros de Django/MariaDB. */
const DATOS = {
  kpis: [
    { etiqueta: "Pedidos totales", valor: "5", cambio: "Ejemplo" },
    { etiqueta: "Confirmados", valor: "3", cambio: "Ejemplo" },
    { etiqueta: "Cancelados", valor: "2", cambio: "Ejemplo" },
    { etiqueta: "Porciones confirmadas", valor: "6", cambio: "Ejemplo" }
  ],
  pedidosPorDia: [
    { dia: "Lun", total: 2 }, { dia: "Mar", total: 4 }, { dia: "Mié", total: 3 },
    { dia: "Jue", total: 2 }, { dia: "Vie", total: 5 }, { dia: "Sáb", total: 0 },
    { dia: "Dom", total: 0 }
  ],
  topProductos: [
    { nombre: "Pollo al horno", unidades: 5 },
    { nombre: "Pasta", unidades: 1 }
  ],
  pedidos: [
    { id: "#001", trabajador: "Ana Pérez", producto: "Pollo al horno", cantidad: 2, estado: "Confirmado", fecha: "2026-11-23" },
    { id: "#002", trabajador: "Luis Ramírez", producto: "Ensalada", cantidad: 1, estado: "Cancelado", fecha: "2026-11-23" },
    { id: "#003", trabajador: "María Torres", producto: "Pasta", cantidad: 1, estado: "Confirmado", fecha: "2026-11-23" },
    { id: "#004", trabajador: "Diego Castro", producto: "Pollo al horno", cantidad: 3, estado: "Confirmado", fecha: "2026-11-23" },
    { id: "#005", trabajador: "Carla Soto", producto: "Pasta", cantidad: 2, estado: "Cancelado", fecha: "2026-11-23" }
  ]
};
