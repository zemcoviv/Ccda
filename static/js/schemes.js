let _schemesData = [];
let _activeSchemeIdx = null;

TAB_LOADERS.schemes = async function() {
  _schemesData = await apiFetch('/schemes');
  renderSchemeCharts();
  renderSchemeCards();
};

function renderSchemeCharts() {
  const sorted = [..._schemesData].sort((a, b) => b.incident_count - a.incident_count);

  // Horizontal bar: incident count
  createChart('chart-schemes-bar', {
    type: 'bar',
    data: {
      labels: sorted.map(s => s.name_ru),
      datasets: [{
        label: 'Инциденты',
        data: sorted.map(s => s.incident_count),
        backgroundColor: PALETTE,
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

  // Pie: share of total
  createChart('chart-schemes-pie', {
    type: 'pie',
    data: {
      labels: sorted.map(s => s.name_ru),
      datasets: [{
        data: sorted.map(s => s.total_count),
        backgroundColor: PALETTE,
        borderColor: '#161b22',
        borderWidth: 1,
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { position: 'bottom', labels: { font: { size: 10 }, padding: 8 } } },
    }
  });

  renderSchemeTrend();
}

function renderSchemeTrend(schemeIdx = null) {
  const schemes = schemeIdx !== null ? [_schemesData[schemeIdx]] : _schemesData.slice(0, 5);
  const allMonths = [...new Set(
    _schemesData.flatMap(s => s.monthly_data.map(m => m.year_month))
  )].sort();

  const datasets = schemes.map((s, i) => ({
    label: s.name_ru,
    data: allMonths.map(ym => {
      const m = s.monthly_data.find(d => d.year_month === ym);
      return m ? m.count : 0;
    }),
    borderColor: PALETTE[i % PALETTE.length],
    backgroundColor: 'transparent',
    tension: 0.4,
    pointRadius: 2,
  }));

  createChart('chart-schemes-trend', {
    type: 'line',
    data: { labels: allMonths, datasets },
    options: {
      responsive: true,
      plugins: { legend: { position: 'top', labels: { font: { size: 11 } } } },
      scales: {
        x: { grid: { color: 'rgba(255,255,255,0.06)' }, ticks: { maxTicksLimit: 12 } },
        y: { grid: { color: 'rgba(255,255,255,0.06)' }, beginAtZero: true },
      }
    }
  });
}

function renderSchemeCards() {
  const container = document.getElementById('scheme-cards');
  if (!container) return;
  container.innerHTML = _schemesData.map((s, i) => `
    <div class="scheme-card ${_activeSchemeIdx === i ? 'active' : ''}"
         onclick="selectScheme(${i})">
      <div class="scheme-card-name">${s.name_ru}</div>
      <div class="scheme-card-stats">
        <span>📋 ${fmtNum(s.incident_count)} инц.</span>
        <span>💰 ${fmtRub(s.total_loss)}</span>
        <span class="${s.yoy_change_pct > 0 ? 'delta-up' : 'delta-down'}">
          ${s.yoy_change_pct > 0 ? '▲' : '▼'} ${Math.abs(s.yoy_change_pct).toFixed(1)}%
        </span>
      </div>
    </div>
  `).join('');
}

window.selectScheme = function(idx) {
  _activeSchemeIdx = _activeSchemeIdx === idx ? null : idx;
  renderSchemeCards();
  renderSchemeTrend(_activeSchemeIdx);
};
