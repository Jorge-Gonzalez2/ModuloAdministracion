(function () {
    const CLAVE_TEMA = "quicklunch-tema";

    // Recuperar la preferencia guardada
    let tema = localStorage.getItem(CLAVE_TEMA);

    // Si no existe, usar el tema del sistema operativo
    if (tema !== "dark" && tema !== "light") {
        tema = window.matchMedia(
            "(prefers-color-scheme: dark)"
        ).matches ? "dark" : "light";
    }

    // Aplicar el tema antes de mostrar la página
    document.documentElement.setAttribute(
        "data-theme", tema
    );

    // Preparar el botón cuando el HTML esté cargado
    document.addEventListener("DOMContentLoaded", function () {
        const boton = document.querySelector(
            "[data-theme-toggle]"
        );

        if (!boton) return;

        function actualizarBoton() {
            const actual = document.documentElement
                .getAttribute("data-theme");

            boton.textContent = actual === "dark"
                ? "☀️ Modo claro"
                : "🌙 Modo oscuro";
        }

        boton.addEventListener("click", function () {
            const actual = document.documentElement
                .getAttribute("data-theme");

            const nuevo = actual === "dark"
                ? "light"
                : "dark";

            document.documentElement.setAttribute(
                "data-theme", nuevo
            );

            localStorage.setItem(CLAVE_TEMA, nuevo);

            actualizarBoton();
        });

        actualizarBoton();
    });
})();