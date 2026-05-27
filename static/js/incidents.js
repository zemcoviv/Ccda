let _incTable = null;

TAB_LOADERS.incidents = async function() {
  initIncidentsTable();
};

function initIncidentsTable() {
  if (_incTable) { _incTable.destroy(); _incTable = null; }

  _incTable = new DataTable('#incidents-table', {
    serverSide: true,
    processing: true,
    language: DATATABLES_RU,
    pageLength: 50,
    dom: 'lrtip',
    ajax: {
      url: '/api/incidents',
      type: 'GET',
      data: function(d) {
        return {
          page: Math.floor(d.start / d.length) + 1,
          per_page: d.length,
          severity: document.getElementById('inc-severity').value || undefined,
          status:   document.getElementById('inc-status').value || undefined,
          search:   document.getElementById('inc-search').value || undefined,
        };
      },
      dataSrc: 'data',
    },
    columns: [
      { data: 'detected_at',  render: d => fmtDate(d), width: '90px' },
      { data: 'title',        render: d => `<span title="${escHtml(d)}">${escHtml(d.substring(0,70))}${d.length>70?'…':''}</span>` },
      { data: 'scheme_name',  render: d => d || '—' },
      { data: 'severity',     render: d => severityBadge(d) },
      { data: 'status',       render: d => statusBadge(d) },
      { data: 'victim_sector',render: d => d || '—' },
      { data: 'region',       render: d => d || '—' },
      { data: 'loss_rub',     render: d => fmtRub(d) },
      { data: 'ioc_count',    render: d => d > 0 ? `<span style="color:#58a6ff">${d}</span>` : '0' },
    ],
    order: [[0, 'desc']],
  });

  const reload = () => _incTable.ajax.reload();
  let _debounce;
  document.getElementById('inc-search').addEventListener('input', () => {
    clearTimeout(_debounce);
    _debounce = setTimeout(reload, 400);
  });
  document.getElementById('inc-severity').addEventListener('change', reload);
  document.getElementById('inc-status').addEventListener('change', reload);
}

function escHtml(s) {
  return String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}
