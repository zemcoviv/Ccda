TAB_LOADERS.sources = async function() {
  await loadSourcesTable();
  await loadNewsItems();
};

async function loadSourcesTable() {
  const sources = await apiFetch('/sources');
  const tbody = document.getElementById('sources-tbody');
  const phaseLabel = {1:'Фаза 1', 2:'Фаза 2', 3:'Фаза 3'};

  tbody.innerHTML = sources.map(s => {
    const statusIcon = s.last_success
      ? `<span class="status-ok">✓ ${fmtDate(s.last_success)}</span>`
      : s.error_msg
        ? `<span class="status-err" title="${escHtml(s.error_msg)}">✗ Ошибка</span>`
        : `<span class="status-none">Не запускался</span>`;

    const phaseClass = `badge-phase${s.phase}`;
    const isActive = s.enabled && s.phase <= 1;
    const canRun = isActive;

    return `<tr>
      <td><span class="badge ${phaseClass}">${phaseLabel[s.phase]||'?'}</span></td>
      <td>${escHtml(s.name_ru)}</td>
      <td>${s.enabled ? (isActive ? '✅ Активен' : '⚙️ Отключён') : '⏸ Отключён'}</td>
      <td>${statusIcon}</td>
      <td>${s.error_msg ? `<span class="status-err" title="${escHtml(s.error_msg)}">⚠ Ошибка</span>` : (s.records_added || 0) + ' зап.'}</td>
      <td>
        ${canRun
          ? `<button class="btn btn-sm btn-primary" onclick="refreshSource('${escHtml(s.connector_id)}', this)">↻ Обновить</button>`
          : s.phase === 2
            ? '<span style="color:#d29922;font-size:0.8rem">Включить: CYBER_MAX_PHASE=2</span>'
            : '<span style="color:#8b949e;font-size:0.8rem">Требует настройки</span>'
        }
      </td>
    </tr>`;
  }).join('');
}

window.refreshSource = async function(connectorId, btn) {
  btn.disabled = true;
  btn.textContent = '…';
  try {
    await fetch(`/api/sources/${encodeURIComponent(connectorId)}/refresh`, {method:'POST'});
    setTimeout(async () => {
      btn.disabled = false;
      btn.textContent = '↻ Обновить';
      await loadSourcesTable();
      await loadNewsItems();
    }, 3000);
  } catch(e) {
    btn.disabled = false;
    btn.textContent = '✗ Ошибка';
  }
};

async function loadNewsItems() {
  const items = await apiFetch('/sources/news?limit=30');
  const container = document.getElementById('news-feed');
  if (!items.length) {
    container.innerHTML = '<p style="color:#8b949e">Новостей пока нет. Нажмите «Обновить» для источников Фазы 1.</p>';
    return;
  }
  const schemeLabels = {
    phone_fraud:'Телефонное мошенничество', phishing_gosuslugi:'Фишинг/Госуслуги',
    sbp_theft:'Кража через СБП', fake_bank_call:'Звонок из банка',
    investment_fraud:'Инвест. мошенничество', ransomware:'Ransomware',
    data_breach:'Утечка данных', bec:'BEC', marketplace_scam:'Маркетплейсы',
    credential_stuff:'Credential Stuffing',
  };
  container.innerHTML = items.map(n => `
    <div class="news-item">
      <div class="news-title">
        ${n.url ? `<a href="${escHtml(n.url)}" target="_blank">${escHtml(n.title)}</a>` : escHtml(n.title)}
      </div>
      <div class="news-meta">
        <span>${n.connector_id}</span>
        ${n.scheme_tag ? `<span class="badge badge-investigating" style="margin-left:6px">${schemeLabels[n.scheme_tag]||n.scheme_tag}</span>` : ''}
        ${n.severity_tag ? `<span class="badge badge-${n.severity_tag}" style="margin-left:4px">${n.severity_tag}</span>` : ''}
        <span style="margin-left:8px">${fmtDate(n.created_at)}</span>
      </div>
    </div>
  `).join('');
}

function escHtml(s) {
  return String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}
