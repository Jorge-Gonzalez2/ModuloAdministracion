/**
 * Gráficos del panel (sin librerías externas).
 *
 * Lee los datos que la vista deja en <script id="datos-grafico"> y dibuja:
 *  - un gráfico de líneas con pedidos confirmados y cancelados por día;
 *  - mini gráficos dentro de las tarjetas de indicadores.
 *
 * Cada dato tiene la forma:
 *   {fecha: "2026-11-24", total: 2, confirmados: 1, cancelados: 1, porciones: 3, alto: 130}
 */
(function () {
    "use strict";

    const NS = "http://www.w3.org/2000/svg";

    /** Crea un elemento SVG con sus atributos. */
    function crear(nombre, atributos) {
        const nodo = document.createElementNS(NS, nombre);
        Object.entries(atributos || {}).forEach(([clave, valor]) => {
            nodo.setAttribute(clave, String(valor));
        });
        return nodo;
    }

    /** Convierte "2026-11-24" en "24/11". */
    function formatoDia(iso) {
        const partes = String(iso).split("-");
        return partes.length === 3 ? `${partes[2]}/${partes[1]}` : String(iso);
    }

    /** Lee la lista de días que dejó la vista. Si falla, devuelve una lista vacía. */
    function leerDatos() {
        const nodo = document.getElementById("datos-grafico");
        if (!nodo) return [];
        try {
            const datos = JSON.parse(nodo.textContent);
            return Array.isArray(datos) ? datos : [];
        } catch (error) {
            return [];
        }
    }

    /** Arma una curva suave que pasa por todos los puntos (sin salirse del rango). */
    function trazoSuave(puntos) {
        let d = `M ${puntos[0][0]} ${puntos[0][1]}`;
        for (let i = 1; i < puntos.length; i += 1) {
            const medio = (puntos[i - 1][0] + puntos[i][0]) / 2;
            d += ` C ${medio} ${puntos[i - 1][1]}, ${medio} ${puntos[i][1]}, ${puntos[i][0]} ${puntos[i][1]}`;
        }
        return d;
    }

    /** Dibuja el gráfico de líneas de ``ancho`` píxeles: confirmados contra cancelados por día. */
    function dibujarLineas(contenedor, datos, ancho) {
        const ANCHO = ancho;
        // En pantallas angostas el gráfico es un poco más bajo.
        const ALTO = ancho < 480 ? 230 : 270;
        const margen = { izq: 38, der: 14, arr: 14, abajo: 30 };
        const anchoUtil = ANCHO - margen.izq - margen.der;
        const altoUtil = ALTO - margen.arr - margen.abajo;

        // El eje vertical siempre tiene 4 tramos enteros.
        const mayor = Math.max(1, ...datos.map((d) => Math.max(d.confirmados, d.cancelados)));
        const paso = Math.max(1, Math.ceil(mayor / 4));
        const techo = paso * 4;

        const x = (i) => margen.izq + (datos.length === 1 ? anchoUtil / 2 : (i * anchoUtil) / (datos.length - 1));
        const y = (valor) => margen.arr + altoUtil - (valor / techo) * altoUtil;

        const svg = crear("svg", { viewBox: `0 0 ${ANCHO} ${ALTO}`, focusable: "false", "aria-hidden": "true" });

        // Degradados bajo cada línea.
        const defs = crear("defs");
        [["ok", "var(--ok)"], ["bad", "var(--bad)"]].forEach(([clase, color]) => {
            const grad = crear("linearGradient", { id: `grad-${clase}`, x1: 0, y1: 0, x2: 0, y2: 1 });
            grad.appendChild(crear("stop", { offset: "0%", style: `stop-color:${color};stop-opacity:.32` }));
            grad.appendChild(crear("stop", { offset: "100%", style: `stop-color:${color};stop-opacity:0` }));
            defs.appendChild(grad);
        });
        svg.appendChild(defs);

        // Líneas guía y números del eje vertical.
        for (let k = 0; k <= 4; k += 1) {
            const valor = k * paso;
            svg.appendChild(crear("line", { class: "guia", x1: margen.izq, x2: ANCHO - margen.der, y1: y(valor), y2: y(valor) }));
            const texto = crear("text", { class: "eje eje--y", x: margen.izq - 8, y: y(valor) + 4 });
            texto.textContent = valor;
            svg.appendChild(texto);
        }

        // Fechas del eje horizontal.
        datos.forEach((dia, i) => {
            const texto = crear("text", { class: "eje eje--x", x: x(i), y: ALTO - 8 });
            texto.textContent = formatoDia(dia.fecha);
            svg.appendChild(texto);
        });

        // Cada serie: área, línea y puntos con su dato al pasar el mouse.
        [["confirmados", "ok"], ["cancelados", "bad"]].forEach(([clave, clase]) => {
            const puntos = datos.map((dia, i) => [x(i), y(dia[clave])]);
            const linea = trazoSuave(puntos);
            if (puntos.length > 1) {
                const area = `${linea} L ${puntos[puntos.length - 1][0]} ${y(0)} L ${puntos[0][0]} ${y(0)} Z`;
                svg.appendChild(crear("path", { d: area, fill: `url(#grad-${clase})` }));
                svg.appendChild(crear("path", { d: linea, class: `trazo trazo--${clase}` }));
            }
            puntos.forEach((punto, i) => {
                const radio = i === puntos.length - 1 ? 5.5 : 4;
                const circulo = crear("circle", { class: `punto-dato punto-dato--${clase}`, cx: punto[0], cy: punto[1], r: radio });
                const titulo = crear("title");
                titulo.textContent = `${formatoDia(datos[i].fecha)}: ${datos[i][clave]} ${clave}`;
                circulo.appendChild(titulo);
                svg.appendChild(circulo);
            });
        });

        contenedor.appendChild(svg);
    }

    /** Dibuja el mini gráfico de una tarjeta con los valores de la serie. */
    function dibujarMini(svg, valores) {
        const ANCHO = 64;
        const ALTO = 28;
        const minimo = Math.min(...valores);
        const maximo = Math.max(...valores);
        const rango = maximo - minimo;
        const x = (i) => (valores.length === 1 ? ANCHO / 2 : (i * ANCHO) / (valores.length - 1));
        // Si todos los valores son iguales, la línea queda al medio.
        const y = (valor) => (rango === 0 ? ALTO / 2 : 3 + (ALTO - 6) - ((valor - minimo) / rango) * (ALTO - 6));
        const puntos = valores.map((valor, i) => [x(i), y(valor)]);

        if (puntos.length > 1) {
            svg.appendChild(crear("path", {
                d: trazoSuave(puntos), fill: "none", stroke: "currentColor",
                "stroke-width": 2, "stroke-linecap": "round",
            }));
        }
        const ultimo = puntos[puntos.length - 1];
        svg.appendChild(crear("circle", { cx: ultimo[0], cy: ultimo[1], r: 2.8, fill: "currentColor" }));
    }

    document.addEventListener("DOMContentLoaded", () => {
        const datos = leerDatos();
        if (datos.length === 0) return;

        const contenedor = document.getElementById("grafico-lineas");
        if (contenedor) {
            let anchoDibujado = 0;
            // Se dibuja de nuevo si cambia el ancho de la tarjeta (girar el celular,
            // redimensionar la ventana o mostrar la vista que estaba oculta).
            const redibujar = () => {
                const ancho = Math.round(contenedor.clientWidth);
                if (ancho === 0 || ancho === anchoDibujado) return;
                anchoDibujado = ancho;
                contenedor.textContent = "";
                dibujarLineas(contenedor, datos, ancho);
            };
            redibujar();
            if (typeof ResizeObserver === "function") {
                new ResizeObserver(redibujar).observe(contenedor);
            } else {
                window.addEventListener("resize", redibujar);
            }
        }

        document.querySelectorAll("svg.spark[data-serie]").forEach((svg) => {
            dibujarMini(svg, datos.map((dia) => dia[svg.dataset.serie] || 0));
        });
    });
})();
