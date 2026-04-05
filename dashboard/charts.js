const API = "http://localhost:5000";
let barChart, donutChart, trendChart;

async function loadAll() {
  await loadSummary();
  await loadBarChart();
  await loadDonutChart();
  await loadTrend();
}

// ── Metric Cards ──────────────────────────────────────────────────────────────
async function loadSummary() {
  const year = document.getElementById("yearFilter").value;
  const res  = await fetch(`${API}/api/summary?year=${year}`);
  const d    = await res.json();
  document.getElementById("totalCases").textContent  = d.total_cases.toLocaleString();
  document.getElementById("totalMurder").textContent = d.total_murder.toLocaleString();
  document.getElementById("totalWomen").textContent  = d.crimes_against_women.toLocaleString();
  document.getElementById("highestState").textContent = d.highest_crime_state;
}

// ── Bar Chart ─────────────────────────────────────────────────────────────────
async function loadBarChart() {
  const year  = document.getElementById("yearFilter").value;
  const crime = document.getElementById("crimeFilter").value;
  const res   = await fetch(`${API}/api/top?year=${year}&crime=${crime}&n=10`);
  const data  = await res.json();

  if (barChart) barChart.destroy();
  barChart = new Chart(document.getElementById("barChart"), {
    type: "bar",
    data: {
      labels: data.map(d => d.state),
      datasets: [{
        label: crime.replace(/_/g, " "),
        data: data.map(d => d[crime]),
        backgroundColor: "#1a56a0",
        borderRadius: 5,
      }]
    },
    options: {
      indexAxis: "y",
      responsive: true,
      plugins: { legend: { display: false } },
      scales: { x: { beginAtZero: true } }
    }
  });
}

// ── Donut Chart ───────────────────────────────────────────────────────────────
async function loadDonutChart() {
  const year = document.getElementById("yearFilter").value;
  const res  = await fetch(`${API}/api/breakdown?year=${year}`);
  const data = await res.json();

  if (donutChart) donutChart.destroy();
  donutChart = new Chart(document.getElementById("donutChart"), {
    type: "doughnut",
    data: {
      labels: Object.keys(data),
      datasets: [{
        data: Object.values(data),
        backgroundColor: [
          "#d63b3b","#e89c2f","#1a56a0",
          "#2e7d52","#7b3fa0","#c0392b","#16a085","#e67e22"
        ],
        borderWidth: 0
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { position: "right", labels: { font: { size: 11 } } } },
      cutout: "60%"
    }
  });
}

// ── Trend Chart ───────────────────────────────────────────────────────────────
async function loadTrend() {
  const res  = await fetch(`${API}/api/trend`);
  const data = await res.json();

  const datasets = [];

  const add = (id, label, key, color) => {
    if (document.getElementById(id).checked) {
      datasets.push({
        label,
        data        : data.map(d => d[key]),
        borderColor : color,
        backgroundColor: color + "18",
        fill        : key === "total_ipc",
        tension     : 0.4,
        pointRadius : 4,
      });
    }
  };

  add("chkTotal",    "Total IPC",            "total_ipc",            "#1a56a0");
  add("chkMurder",   "Murder",               "murder",               "#d63b3b");
  add("chkRape",     "Rape",                 "rape",                 "#e89c2f");
  add("chkWomen",    "Crimes Against Women", "crimes_against_women", "#7b3fa0");
  add("chkProperty", "Property Crimes",      "property_crimes",      "#2e7d52");

  if (trendChart) trendChart.destroy();
  trendChart = new Chart(document.getElementById("trendChart"), {
    type: "line",
    data: {
      labels: data.map(d => d.year),
      datasets
    },
    options: {
      responsive: true,
      plugins: { legend: { position: "top", labels: { font: { size: 12 } } } },
      scales: { y: { beginAtZero: false } }
    }
  });
}

loadAll();