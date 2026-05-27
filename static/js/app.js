// Global state
window._loaded = {};
window._charts = {};

// Chart.js global defaults
Chart.defaults.color = '#8b949e';
Chart.defaults.borderColor = 'rgba(255,255,255,0.08)';
Chart.defaults.font.family = "'Segoe UI', system-ui, sans-serif";
Chart.defaults.font.size = 12;
Chart.defaults.plugins.legend.labels.boxWidth = 12;

const PALETTE = [
  '#58a6ff','#f85149','#3fb950','#d29922','#bc8cff',
  '#79c0ff','#ff7b72','#7ee787','#e3b341','#d2a8ff'
];

const SEVERITY_COLORS = {
  critical: '#f85149', high: '#f0883e', medium: '#d29922', low: '#3fb950'
};

const DATATABLES_RU = {
  emptyTable:     "Нет данных",
  info:           "Показано _START_ – _END_ из _TOTAL_ записей",
  infoEmpty:      "Показано 0 из 0 записей",
  infoFiltered:   "(отфильтровано из _MAX_)",
  lengthMenu:     "Показывать _MENU_ записей",
  loadingRecords: "Загрузка...",
  processing:     "Обработка...",
  search:         "Поиск:",
  zeroRecords:    "Совпадений не найдено",
  paginate:       { first: "«", last: "»", next: "›", previous: "‹" },
};

async function apiFetch(path) {
  const res = await fetch('/api' + path);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

function destroyChart(id) {
  if (window._charts[id]) {
    window._charts[id].destroy();
    delete window._charts[id];
  }
}

function createChart(id, config) {
  destroyChart(id);
  const ctx = document.getElementById(id)?.getContext('2d');
  if (!ctx) return null;
  const chart = new Chart(ctx, config);
  window._charts[id] = chart;
  return chart;
}

function fmtRub(v) {
  if (!v) return '—';
  if (v >= 1e9) return (v / 1e9).toFixed(1) + ' млрд ₽';
  if (v >= 1e6) return (v / 1e6).toFixed(1) + ' млн ₽';
  if (v >= 1e3) return (v / 1e3).toFixed(0) + ' тыс ₽';
  return Math.round(v) + ' ₽';
}

function fmtNum(v) {
  if (!v) return '0';
  if (v >= 1e6) return (v / 1e6).toFixed(1) + 'M';
  if (v >= 1e3) return (v / 1e3).toFixed(0) + 'K';
  return v.toString();
}

function fmtDate(s) {
  if (!s) return '—';
  return new Date(s).toLocaleDateString('ru-RU', {day:'2-digit',month:'2-digit',year:'numeric'});
}

function severityBadge(s) {
  const labels = {critical:'Критический',high:'Высокий',medium:'Средний',low:'Низкий'};
  return `<span class="badge badge-${s}">${labels[s]||s}</span>`;
}

function statusBadge(s) {
  const labels = {open:'Открыт',investigating:'Расследуется',contained:'Нейтрализован',closed:'Закрыт'};
  return `<span class="badge badge-${s}">${labels[s]||s}</span>`;
}

function typeBadge(t) {
  return `<span class="badge badge-${t}">${t.toUpperCase()}</span>`;
}

function confBar(v) {
  const color = v >= 80 ? '#f85149' : v >= 60 ? '#d29922' : '#58a6ff';
  return `<div class="conf-bar"><div class="conf-track"><div class="conf-fill" style="width:${v}%;background:${color}"></div></div><span>${v}%</span></div>`;
}

// Tab routing
const TAB_LOADERS = {};

function activateTab(tab) {
  document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab-bar a').forEach(a => a.classList.remove('active'));
  const pane = document.getElementById(tab);
  const link = document.querySelector(`.tab-bar a[href="#${tab}"]`);
  if (pane) pane.classList.add('active');
  if (link) link.classList.add('active');
  if (!window._loaded[tab] && TAB_LOADERS[tab]) {
    window._loaded[tab] = true;
    TAB_LOADERS[tab]();
  }
}

window.addEventListener('hashchange', () => {
  const tab = location.hash.slice(1) || 'dashboard';
  activateTab(tab);
});

window.addEventListener('load', () => {
  const tab = location.hash.slice(1) || 'dashboard';
  activateTab(tab);
  loadNavMeta();
});

async function loadNavMeta() {
  try {
    const h = await apiFetch('/health');
    document.getElementById('nav-db-count').textContent =
      `${h.incident_count.toLocaleString('ru')} инц.`;
  } catch(e) {}
}
