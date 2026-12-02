/**
 * Panel ADM — Utilitaires Chart.js
 * Fonctions partagées pour créer des graphiques cohérents.
 */

/**
 * Options communes pour tous les graphiques en ligne.
 * @param {number} yMin - Valeur min de l'axe Y (défaut 0).
 * @param {number} yMax - Valeur max de l'axe Y (défaut 100).
 */
function lineChartOptions(yMin = 0, yMax = 100) {
  return {
    responsive: true,
    maintainAspectRatio: false,
    animation: { duration: 300 },
    interaction: { mode: 'index', intersect: false },
    scales: {
      x: {
        ticks: { color: '#94a3b8', maxTicksLimit: 8, font: { size: 11 } },
        grid:  { color: 'rgba(255,255,255,0.04)' },
        border:{ color: 'rgba(255,255,255,0.06)' },
      },
      y: {
        min: yMin, max: yMax,
        ticks: { color: '#94a3b8', font: { size: 11 } },
        grid:  { color: 'rgba(255,255,255,0.04)' },
        border:{ color: 'rgba(255,255,255,0.06)' },
      },
    },
    plugins: {
      legend: { display: false },
      tooltip: {
        backgroundColor: 'rgba(26,29,46,0.95)',
        borderColor: '#2d3748',
        borderWidth: 1,
        titleColor: '#e2e8f0',
        bodyColor: '#94a3b8',
        padding: 10,
      },
    },
  };
}

/**
 * Crée un graphique ligne simple.
 * @param {string} canvasId - ID du canvas HTML.
 * @param {string} label    - Libellé du dataset.
 * @param {string} color    - Couleur CSS rgb(...).
 * @param {Array}  data     - Données.
 * @param {Array}  labels   - Labels axe X.
 */
function createLineChart(canvasId, label, color, data, labels) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;
  return new Chart(ctx.getContext('2d'), {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label,
        data,
        borderColor: color,
        backgroundColor: color.replace('rgb(', 'rgba(').replace(')', ', 0.08)'),
        borderWidth: 2,
        pointRadius: 0,
        pointHoverRadius: 4,
        fill: true,
        tension: 0.4,
      }],
    },
    options: lineChartOptions(),
  });
}

/**
 * Crée un graphique ligne double (réseau IN/OUT).
 */
function createNetworkChart(canvasId, dataIn, dataOut, labels) {
  const ctx = document.getElementById(canvasId);
  if (!ctx) return null;
  return new Chart(ctx.getContext('2d'), {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Entrant (MB/s)',
          data: dataIn,
          borderColor: '#48bb78',
          backgroundColor: 'rgba(72,187,120,0.08)',
          borderWidth: 2, pointRadius: 0, pointHoverRadius: 4,
          fill: true, tension: 0.4,
        },
        {
          label: 'Sortant (MB/s)',
          data: dataOut,
          borderColor: '#ed8936',
          backgroundColor: 'rgba(237,137,54,0.08)',
          borderWidth: 2, pointRadius: 0, pointHoverRadius: 4,
          fill: true, tension: 0.4,
        },
      ],
    },
    options: {
      ...lineChartOptions(0, undefined),
      plugins: {
        legend: {
          display: true,
          labels: { color: '#94a3b8', font: { size: 11 }, boxWidth: 12 },
        },
        tooltip: {
          backgroundColor: 'rgba(26,29,46,0.95)',
          borderColor: '#2d3748', borderWidth: 1,
          titleColor: '#e2e8f0', bodyColor: '#94a3b8', padding: 10,
        },
      },
    },
  });
}

/**
 * Met à jour un graphique existant avec de nouvelles données.
 */
function updateChart(chart, labels, ...datasetsData) {
  if (!chart) return;
  chart.data.labels = labels;
  datasetsData.forEach((d, i) => {
    if (chart.data.datasets[i]) chart.data.datasets[i].data = d;
  });
  chart.update('none');
}

/**
 * Détermine la couleur CSS d'une valeur de métrique en pourcentage.
 */
function metricColor(value) {
  if (value > 85) return '#fc8181';
  if (value > 65) return '#ed8936';
  return '#48bb78';
}
