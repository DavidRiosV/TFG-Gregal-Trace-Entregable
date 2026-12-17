// Gráficas de gasto con Chart.js (Hito 4): detalle del proyecto y Estadísticas.
// Los datos los escribe Django en la página con json_script (id «datos-graficos»);
// aquí solo se dibujan. Si Chart.js no carga (sin internet), quedan las tablas con los datos.
(function () {
    var nodo = document.getElementById("datos-graficos");
    if (!nodo || typeof Chart === "undefined") { return; }
    var datos = JSON.parse(nodo.textContent);
    // Se dibuja cuando ya ha cargado la fuente de la página: si no, Chart.js mide los números
    // con otra fuente y los del eje se cortan por la izquierda
    (document.fonts ? document.fonts.ready : Promise.resolve()).then(dibujar);

    function dibujar() {
        // Colores: verde de la marca para el material y azul para las horas (comprobados para daltonismo)
        var COLOR_MATERIAL = "#2E5E1E";
        var COLOR_HORAS = "#0F6CBD";
        // En modo oscuro: texto, rejilla y fondo con los colores del tema oscuro
        var oscuro = document.documentElement.dataset.tema === "oscuro";
        var TEXTO_SUAVE = oscuro ? "#A7B59D" : "#56664D";
        var REJILLA = oscuro ? "#2C3A25" : "#E6ECE0";
        var FONDO = oscuro ? "#172013" : "#FFFFFF";

        var euros = new Intl.NumberFormat("es-ES", { style: "currency", currency: "EUR", maximumFractionDigits: 0 });
        var eurosExactos = new Intl.NumberFormat("es-ES", { style: "currency", currency: "EUR" });

        Chart.defaults.font.family = getComputedStyle(document.body).fontFamily;
        Chart.defaults.color = TEXTO_SUAVE;
        Chart.defaults.animation = window.matchMedia("(prefers-reduced-motion: reduce)").matches ? false : { duration: 400 };

        // Ejes discretos: rejilla fina y continua solo en horizontal, valores redondos en euros
        function ejeEuros() {
            return {
                beginAtZero: true,
                border: { display: false },
                grid: { color: REJILLA },
                ticks: { maxTicksLimit: 5, callback: function (valor) { return euros.format(valor); } }
            };
        }
        var ejeCategorias = { grid: { display: false }, border: { color: REJILLA } };

        var leyenda = { position: "top", align: "start", labels: { usePointStyle: true, pointStyle: "rectRounded", boxWidth: 10, boxHeight: 10, padding: 16 } };

        // Columnas apiladas material + horas: barras finas (24 px), esquinas redondeadas solo arriba
        // y una línea blanca de 2 px que separa los dos tramos
        function columnasApiladas(lienzo, etiquetas, material, horas) {
            return new Chart(lienzo, {
                type: "bar",
                data: {
                    labels: etiquetas,
                    datasets: [
                        { label: "Material", data: material, backgroundColor: COLOR_MATERIAL, maxBarThickness: 24, minBarLength: 3, borderRadius: 0, borderSkipped: false },
                        { label: "Horas", data: horas, backgroundColor: COLOR_HORAS, maxBarThickness: 24,
                          borderRadius: { topLeft: 4, topRight: 4 }, borderSkipped: false, borderColor: FONDO, borderWidth: { bottom: 2 } }
                    ]
                },
                options: {
                    maintainAspectRatio: false,
                    layout: { padding: { left: 4 } },
                    interaction: { mode: "index", intersect: false },
                    scales: { x: Object.assign({ stacked: true }, ejeCategorias), y: Object.assign({ stacked: true }, ejeEuros()) },
                    plugins: {
                        legend: leyenda,
                        tooltip: {
                            callbacks: {
                                label: function (c) { return " " + c.dataset.label + ": " + eurosExactos.format(c.parsed.y); },
                                footer: function (elementos) {
                                    var total = elementos.reduce(function (suma, e) { return suma + e.parsed.y; }, 0);
                                    return "Total: " + eurosExactos.format(total);
                                }
                            }
                        }
                    }
                }
            });
        }

        // ---------- Detalle del proyecto ----------
        var reparto = document.getElementById("grafica-reparto");
        if (reparto && datos.reparto) {
            new Chart(reparto, {
                type: "doughnut",
                data: {
                    labels: ["Material", "Horas"],
                    datasets: [{ data: [datos.reparto.material, datos.reparto.horas], backgroundColor: [COLOR_MATERIAL, COLOR_HORAS], borderColor: FONDO, borderWidth: 2 }]
                },
                options: {
                    maintainAspectRatio: false,
                    cutout: "64%",
                    plugins: {
                        // La leyenda va en HTML debajo, con el importe de cada parte
                        legend: { display: false },
                        tooltip: {
                            callbacks: {
                                label: function (c) {
                                    var total = c.dataset.data.reduce(function (a, b) { return a + b; }, 0);
                                    var porcentaje = total ? Math.round(c.parsed * 100 / total) : 0;
                                    return " " + c.label + ": " + eurosExactos.format(c.parsed) + " (" + porcentaje + " %)";
                                }
                            }
                        }
                    }
                }
            });
        }
        var semanas = document.getElementById("grafica-semanas");
        if (semanas && datos.semanas) {
            columnasApiladas(semanas,
                datos.semanas.map(function (s) { return s.semana; }),
                datos.semanas.map(function (s) { return s.material; }),
                datos.semanas.map(function (s) { return s.horas; }));
        }

        // ---------- Estadísticas ----------
        var meses = document.getElementById("grafica-meses");
        if (meses && datos.meses) {
            columnasApiladas(meses,
                datos.meses.map(function (m) { return m.mes; }),
                datos.meses.map(function (m) { return m.material; }),
                datos.meses.map(function (m) { return m.horas; }));
        }
    }
})();
