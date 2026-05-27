TAB_LOADERS.dashboard = async function() {
  const data = await apiFetch('/dashboard');

  // Metric cards
  document.getElementById('m-incidents').textContent = fmtNum(data.total_incidents);
  document.getElementById('m-indicators').textContent = fmtNum(data.total_indicators);
  document.getElementById('m-schemes').textContent = data.total_schemes;
  document.getElementById('m-loss').textContent = fmtRub(data.total_loss_rub);
  document.getElementById('m-critical').textContent = data.critical_incidents;
  document.getElementById('m-news').textContent = data.recent_news;

  // Monthly trend (line chart)
  createChart('chart-monthly', {
    type: 'line',
    data: {
      labels: data.monthly_trend.map(d => d.month),
      datasets: [{
        label: 'Инциденты',
        data: data.monthly_trend.map(d => d.count),
        borderColor: '#58a6ff',
        backgroundColor: 'rgba(88,166,255,0.1)',
        tension: 0.4,
        fill: true,
        pointRadius: 3,
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { color: 'rgba(255,255,255,0.06)' }, ticks: { maxTicksLimit: 12 } },
        y: { grid: { color: 'rgba(255,255,255,0.06)' }, beginAtZero: true },
      }
    }
  });

  // Severity doughnut
  const sev = data.severity_breakdown;
  const sevOrder = ['critical','high','medium','low'];
  const sevLabels = {critical:'Критический',high:'Высокий',medium:'Средний',low:'Низкий'};
  createChart('chart-severity', {
    type: 'doughnut',
    data: {
      labels: sevOrder.map(s => sevLabels[s]),
      datasets: [{
        data: sevOrder.map(s => sev[s] || 0),
        backgroundColor: sevOrder.map(s => SEVERITY_COLORS[s]),
        borderWidth: 1,
        borderColor: '#161b22',
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { position: 'right' } },
      cutout: '65%',
    }
  });

  // Top-5 schemes horizontal bar
  createChart('chart-top-schemes', {
    type: 'bar',
    data: {
      labels: data.scheme_top5.map(s => s.name),
      datasets: [{
        label: 'Инциденты',
        data: data.scheme_top5.map(s => s.count),
        backgroundColor: PALETTE.slice(0, 5),
        borderWidth: 0,
      }]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { color: 'rgba(255,255,255,0.06)' }, beginAtZero: true },
        y: { grid: { display: false }, ticks: { font: { size: 11 } } },
      }
    }
  });

  // Sector polar area
  const sectors = data.sector_breakdown;
  createChart('chart-sectors', {
    type: 'polarArea',
    data: {
      labels: sectors.map(s => s.sector),
      datasets: [{
        data: sectors.map(s => s.count),
        backgroundColor: PALETTE.map(c => c + 'cc'),
        borderColor: '#161b22',
        borderWidth: 1,
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { position: 'right', labels: { font: { size: 11 } } } },
    }
  });
};
