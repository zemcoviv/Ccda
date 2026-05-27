let _iocTable = null;

TAB_LOADERS.indicators = async function() {
  const stats = await apiFetch('/indicators/stats');
  renderIocChart(stats);
  initIocTable();
};

function renderIocChart(stats) {
  const byType = stats.by_type;
  const typeLabels = {ip:'IP',domain:'Домен',url:'URL',hash:'Хэш',email:'Email',phone:'Телефон'};
  const types = Object.keys(byType);

  createChart('chart-ioc-types', {
    type: 'doughnut',
    data: {
      labels: types.map(t => typeLabels[t] || t),
      datasets: [{
        data: types.map(t => byType[t]),
        backgroundColor: PALETTE,
        borderColor: '#161b22',
        borderWidth: 1,
      }]
    },
    options: {
      responsive: true,
      cutout: '60%',
      plugins: {
        legend: { position: 'bottom', labels: { font: { size: 11 }, padding: 10 } }
      }
    }
  });
}

function initIocTable() {
  if (_iocTable) { _iocTable.destroy(); _iocTable = null; }

  _iocTable = new DataTable('#ioc-table', {
    serverSide: true,
    processing: true,
    language: DATATABLES_RU,
    pageLength: 50,
    dom: 'lrtip',
    ajax: {
      url: '/api/indicators',
      type: 'GET',
      data: function(d) {
        return {
          page: Math.floor(d.start / d.length) + 1,
          per_page: d.length,
          search: document.getElementById('ioc-search').value || undefined,
          type: document.getElementById('ioc-type').value || undefined,
          active_only: document.getElementById('ioc-active').checked || undefined,
        };
      },
      dataSrc: 'data',
    },
    columns: [
      { data: 'type',        render: d => typeBadge(d) },
      { data: 'value',       render: d => `<code style="font-size:0.8rem">${escHtml(d)}</code>` },
      { data: 'threat_type', render: d => d || '—' },
      { data: 'confidence',  render: d => confBar(d) },
      { data: 'source',      render: d => d || '—' },
      { data: 'first_seen',  render: d => fmtDate(d) },
      { data: 'is_active',   render: d => d
          ? '<span class="badge badge-active">Активен</span>'
          : '<span class="badge badge-inactive">Архив</span>' },
    ],
    order: [[5, 'desc']],
  });

  // Filter controls
  const reload = () => _iocTable.ajax.reload();
  let _debounce;
  document.getElementById('ioc-search').addEventListener('input', () => {
    clearTimeout(_debounce);
    _debounce = setTimeout(reload, 400);
  });
  document.getElementById('ioc-type').addEventListener('change', reload);
  document.getElementById('ioc-active').addEventListener('change', reload);
}

function escHtml(s) {
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}
