const ctx = document.getElementById("comparativoChart");

new Chart(ctx, {
  type: "bar",
  data: {
    labels: ["Temperatura", "Energia", "Umidade", "Ocupação", "Gás", "Fumaça"],
    datasets: [{
      label: "Média dos Sensores",
      data: [
        parseFloat(document.querySelectorAll(".kpi-value")[0].innerText),
        parseFloat(document.querySelectorAll(".kpi-value")[1].innerText),
        parseFloat(document.querySelectorAll(".kpi-value")[2].innerText),
        parseFloat(document.querySelectorAll(".kpi-value")[3].innerText),
        parseFloat(document.querySelectorAll(".kpi-value")[4].innerText),
        parseFloat(document.querySelectorAll(".kpi-value")[5].innerText)
      ],
      backgroundColor: [
        "#7dad93", "#018790", "#0a516d", "#bacca4", "#f70a0a", "#f1a208"
      ],
      borderWidth: 1
    }]
  },
  options: {
    scales: {
      x: { ticks: { color: "#fff" } },
      y: { ticks: { color: "#fff" } }
    },
    plugins: { legend: { labels: { color: "#fff" } } }
  }
});
