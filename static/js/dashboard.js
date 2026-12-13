document.addEventListener("DOMContentLoaded", () => {

    const botones = document.querySelectorAll(".nav[data-vista]");
    const vistas = document.querySelectorAll(".vista");

    function activarVista(nombre) {

        botones.forEach((boton) => {
            const activo = boton.dataset.vista === nombre;

            boton.classList.toggle("is-active", activo);
            boton.setAttribute("aria-pressed", String(activo));
        });

        vistas.forEach((vista) => {
            vista.hidden = vista.id !== `vista-${nombre}`;
        });

        // El título y el subtítulo de la barra superior dependen de la vista.
        document.querySelectorAll("[data-vista-texto]").forEach((texto) => {
            texto.hidden = texto.dataset.vistaTexto !== nombre;
        });
    }

    botones.forEach((boton) => {
        boton.addEventListener("click", () => {
            activarVista(boton.dataset.vista);
        });
    });

    const parametros = new URLSearchParams(window.location.search);

    const mostrarPedidos = [
        "vista",
        "fecha",
        "estado",
        "trabajador"
    ].some((clave) => parametros.has(clave));

    activarVista(mostrarPedidos ? "pedidos" : "resumen");

});
