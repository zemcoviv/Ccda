const STAGE_COLORS = {
  reconnaissance:        '#1a4a7a',
  weaponization:         '#7a1a1a',
  delivery:              '#7a4a1a',
  exploitation:          '#7a6a1a',
  installation:          '#1a5a4a',
  command_and_control:   '#1a1a5a',
  actions_on_objectives: '#4a1a7a',
};

const STAGE_ICONS = {
  reconnaissance: '🔭', weaponization: '⚙️', delivery: '📨',
  exploitation: '💥', installation: '💾',
  command_and_control: '📡', actions_on_objectives: '🎯',
};

let _kcData = [];
let _selectedStage = null;
let _kcDetailChart = null;

TAB_LOADERS.killchain = async function() {
  _kcData = await apiFetch('/kill-chain');
  renderKillChainSVG();
  renderKcOverview();
};

function renderKillChainSVG() {
  const container = document.getElementById('kc-svg-container');
  if (!container) return;
  container.innerHTML = '';

  const n = _kcData.length;
  const W = 1100;
  const boxW = 130;
  const boxH = 190;
  const gap = (W - n * boxW) / (n + 1);
  const H = boxH + 30;

  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  svg.setAttribute('preserveAspectRatio', 'xMidYMid meet');
  svg.style.width = '100%';
  svg.style.maxWidth = '100%';
  svg.classList.add('kc-svg');

  _kcData.forEach((stage, i) => {
    const x = gap + i * (boxW + gap);
    const color = STAGE_COLORS[stage.stage] || '#333';

    // Arrow between stages
    if (i > 0) {
      const ax = x - gap / 2;
      const arrow = document.createElementNS('http://www.w3.org/2000/svg', 'text');
      arrow.setAttribute('x', ax);
      arrow.setAttribute('y', boxH / 2 + 8);
      arrow.setAttribute('text-anchor', 'middle');
      arrow.setAttribute('fill', '#555');
      arrow.setAttribute('font-size', '18');
      arrow.textContent = '▶';
      svg.appendChild(arrow);
    }

    const g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
    g.classList.add('kc-stage');
    g.dataset.stage = stage.stage;
    g.style.cursor = 'pointer';
    g.addEventListener('click', () => onStageClick(stage, g));

    // Box
    const rect = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
    rect.setAttribute('x', x);
    rect.setAttribute('y', 5);
    rect.setAttribute('width', boxW);
    rect.setAttribute('height', boxH);
    rect.setAttribute('rx', 8);
    rect.setAttribute('fill', color);
    rect.setAttribute('opacity', _selectedStage === stage.stage ? '1' : '0.85');
    g.appendChild(rect);

    // Icon
    const icon = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    icon.setAttribute('x', x + boxW / 2);
    icon.setAttribute('y', 32);
    icon.setAttribute('text-anchor', 'middle');
    icon.setAttribute('font-size', '20');
    icon.textContent = STAGE_ICONS[stage.stage] || '●';
    g.appendChild(icon);

    // Stage label
    const label = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    label.setAttribute('x', x + boxW / 2);
    label.setAttribute('y', 54);
    label.setAttribute('text-anchor', 'middle');
    label.setAttribute('fill', 'white');
    label.setAttribute('font-weight', 'bold');
    label.setAttribute('font-size', '11');
    label.textContent = stage.label;
    g.appendChild(label);

    // Stats
    const stats = [
      `${stage.technique_count} техник`,
      `${fmtNum(stage.total_incidents)} инц.`,
      `Обн: ${Math.round(stage.avg_detection_rate * 100)}%`,
    ];
    stats.forEach((txt, si) => {
      const t = document.createElementNS('http://www.w3.org/2000/svg', 'text');
      t.setAttribute('x', x + boxW / 2);
      t.setAttribute('y', 72 + si * 15);
      t.setAttribute('text-anchor', 'middle');
      t.setAttribute('fill', 'rgba(255,255,255,0.75)');
      t.setAttribute('font-size', '10');
      t.textContent = txt;
      g.appendChild(t);
    });

    // Top-3 techniques
    stage.techniques.slice(0, 4).forEach((tech, ti) => {
      const t = document.createElementNS('http://www.w3.org/2000/svg', 'text');
      t.setAttribute('x', x + 6);
      t.setAttribute('y', 122 + ti * 16);
      t.setAttribute('fill', 'rgba(255,255,255,0.85)');
      t.setAttribute('font-size', '9');
      t.setAttribute('font-family', 'monospace');
      const short = tech.name_ru ? tech.name_ru.substring(0, 16) : tech.name.substring(0, 16);
      t.textContent = `${tech.technique_id}: ${short}`;
      g.appendChild(t);
    });

    svg.appendChild(g);
  });

  container.appendChild(svg);
}

function renderKcOverview() {
  createChart('chart-kc-overview', {
    type: 'bar',
    data: {
      labels: _kcData.map(s => s.label),
      datasets: [
        {
          label: 'Инциденты',
          data: _kcData.map(s => s.total_incidents),
          backgroundColor: _kcData.map(s => STAGE_COLORS[s.stage] + 'cc'),
          yAxisID: 'y',
        },
        {
          label: 'Уровень обнаружения (%)',
          data: _kcData.map(s => Math.round(s.avg_detection_rate * 100)),
          type: 'line',
          borderColor: '#3fb950',
          backgroundColor: 'transparent',
          tension: 0.4,
          yAxisID: 'y2',
          pointRadius: 5,
        }
      ]
    },
    options: {
      responsive: true,
      plugins: { legend: { position: 'top' } },
      scales: {
        y:  { beginAtZero: true, grid: { color: 'rgba(255,255,255,0.06)' }, position: 'left' },
        y2: { beginAtZero: true, max: 100, grid: { display: false }, position: 'right' },
        x:  { grid: { display: false } },
      }
    }
  });
}

function onStageClick(stage, gElement) {
  _selectedStage = _selectedStage === stage.stage ? null : stage.stage;

  // Re-render SVG to update opacity
  renderKillChainSVG();

  const detail = document.getElementById('kc-detail');
  if (!_selectedStage) {
    detail.classList.remove('visible');
    return;
  }

  detail.classList.add('visible');
  document.getElementById('kc-detail-title').textContent =
    `${STAGE_ICONS[stage.stage]} ${stage.label} — техники`;

  // Technique table
  const tbody = document.getElementById('kc-tech-tbody');
  tbody.innerHTML = stage.techniques.map(t => `
    <tr>
      <td><a href="${t.url}" target="_blank" style="color:#58a6ff">${t.technique_id}</a></td>
      <td>${t.name_ru || t.name}</td>
      <td>${fmtNum(t.incident_count)}</td>
      <td>${confBar(Math.round(t.detection_rate * 100))}</td>
    </tr>
  `).join('');

  // Detail chart
  createChart('chart-kc-detail', {
    type: 'bar',
    data: {
      labels: stage.techniques.map(t => t.technique_id),
      datasets: [{
        label: 'Инциденты',
        data: stage.techniques.map(t => t.incident_count),
        backgroundColor: STAGE_COLORS[stage.stage] + 'cc',
        borderWidth: 0,
      }]
    },
    options: {
      indexAxis: 'y',
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        x: { beginAtZero: true, grid: { color: 'rgba(255,255,255,0.06)' } },
        y: { grid: { display: false } },
      }
    }
  });
}
