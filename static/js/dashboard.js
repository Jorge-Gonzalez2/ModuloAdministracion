/* Visualización y navegación del prototipo; la sesión y permisos se gestionan en Django. */
document.addEventListener("DOMContentLoaded", () => {
  // Datos de demostración, no de la base de datos.
  if (typeof DATOS !== "undefined") {
    const kpis = document.getElementById("kpis");
    DATOS.kpis.forEach((k) => {
      const div = document.createElement("div");
      const dt = document.createElement("dt"); dt.textContent = k.etiqueta;
      const dd = document.createElement("dd"); dd.textContent = k.valor;
      const small = document.createElement("small"); small.textContent = k.cambio;
      dd.appendChild(small); div.append(dt, dd); kpis.appendChild(div);
    });

    const max = Math.max(1, ...DATOS.pedidosPorDia.map((d) => d.total));
    const grafico = document.getElementById("grafico");
    DATOS.pedidosPorDia.forEach((d) => {
      const bar = document.createElement("div");
      const span = document.createElement("span"); span.textContent = d.total;
      const i = document.createElement("i");
      i.style.height = `${Math.round(d.total / max * 130)}px`;
      const em = document.createElement("em"); em.textContent = d.dia;
      bar.append(span, i, em); grafico.appendChild(bar);
    });

    const top = document.getElementById("top-productos");
    DATOS.topProductos.forEach((p) => {
      const tr = document.createElement("tr");
      const nombre = document.createElement("td"); nombre.textContent = p.nombre;
      const cantidad = document.createElement("td"); cantidad.textContent = p.unidades;
      cantidad.className = "num";
      tr.append(nombre, cantidad); top.appendChild(tr);
    });

    const pedidos = document.getElementById("lista-pedidos");
    DATOS.pedidos.forEach((p) => {
      const tr = document.createElement("tr");
      [p.id, p.trabajador, p.producto, p.cantidad, p.estado, p.fecha].forEach((valor) => {
        const td = document.createElement("td"); td.textContent = valor; tr.appendChild(td);
      });
      pedidos.appendChild(tr);
    });
  }

  // El cambio entre Resumen y Pedidos es puramente visual.
  document.querySelectorAll(".nav[data-vista]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".nav[data-vista]").forEach((b) => {
        const activo = b === btn;
        b.classList.toggle("is-active", activo);
        b.setAttribute("aria-pressed", String(activo));
      });
      document.querySelectorAll(".vista").forEach((vista) => {
        vista.hidden = vista.id !== `vista-${btn.dataset.vista}`;
      });
    });
  });
});
