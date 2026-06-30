// ======================================================
// GESTOR DE GASTOS PERSONALES
// CHART.JS
// ======================================================

// Obtener los datos enviados desde dashboard.html
const datosScript = document.getElementById("datos-graficos");

if (datosScript) {

    const datos = JSON.parse(datosScript.textContent);

    const labelsCategoria = datos.labels_categoria;
    const valoresCategoria = datos.valores_categoria;
    const meses = datos.meses;
    const gastosMes = datos.gastos_mes;

    // ==========================================
    // GRÁFICO DE BARRAS
    // ==========================================

    const barras = document.getElementById("graficoBarras");

    if (barras) {

        new Chart(barras, {

            type: "bar",

            data: {

                labels: labelsCategoria,

                datasets: [{

                    label: "Gastos por Categoría",

                    data: valoresCategoria,

                    backgroundColor: [

                        "#0d6efd",
                        "#198754",
                        "#ffc107",
                        "#dc3545",
                        "#6610f2",
                        "#20c997",
                        "#fd7e14",
                        "#6f42c1"

                    ],

                    borderRadius: 8

                }]

            },

            options: {

                responsive: true,

                plugins: {

                    legend: {

                        display: false

                    }

                }

            }

        });

    }

    // ==========================================
    // GRÁFICO DE PASTEL
    // ==========================================

    const pastel = document.getElementById("graficoPastel");

    if (pastel) {

        new Chart(pastel, {

            type: "pie",

            data: {

                labels: labelsCategoria,

                datasets: [{

                    data: valoresCategoria,

                    backgroundColor: [

                        "#0d6efd",
                        "#198754",
                        "#ffc107",
                        "#dc3545",
                        "#6610f2",
                        "#20c997",
                        "#fd7e14",
                        "#6f42c1"

                    ]

                }]

            },

            options: {

                responsive: true

            }

        });

    }

    // ==========================================
    // GRÁFICO DE LÍNEAS
    // ==========================================

    const linea = document.getElementById("graficoLinea");

    if (linea) {

        new Chart(linea, {

            type: "line",

            data: {

                labels: meses,

                datasets: [{

                    label: "Gastos por Mes",

                    data: gastosMes,

                    borderColor: "#0d6efd",

                    backgroundColor: "rgba(13,110,253,0.2)",

                    borderWidth: 3,

                    fill: true,

                    tension: 0.35,

                    pointRadius: 5,

                    pointHoverRadius: 8

                }]

            },

            options: {

                responsive: true,

                scales: {

                    y: {

                        beginAtZero: true

                    }

                }

            }

        });

    }

}