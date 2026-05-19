function setSearch(val) {
  document.getElementById('domainInput').value = val;
  searchDomains();
}

document.addEventListener('DOMContentLoaded', () => {
  document.getElementById('domainInput').addEventListener('keydown', (e) => {
    if (e.key === 'Enter') searchDomains();
  });

  // Auto-search if there's a ?q= param
  const q = new URLSearchParams(window.location.search).get('q');
  if (q) { document.getElementById('domainInput').value = q; searchDomains(); }
});

async function searchDomains() {
  const raw  = document.getElementById('domainInput').value.trim();
  if (!raw) return;

  // Strip TLD if user typed full domain
  const name = raw.replace(/\.[a-z.]+$/, '').toLowerCase().replace(/\s+/g, '-');

  document.getElementById('resultsSection').style.display = 'none';
  document.getElementById('errorSection').style.display   = 'none';
  document.getElementById('infoCards').style.display      = 'none';
  document.getElementById('loadingSection').style.display = 'flex';

  const btn = document.getElementById('searchBtn');
  btn.disabled = true;

  try {
    const res  = await fetch('/api/domains/check', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name }),
    });
    const data = await res.json();

    if (data.error) {
      showError(data.error);
      return;
    }

    renderResults(data);
  } catch (err) {
    showError('Search failed — is the app running?');
  } finally {
    document.getElementById('loadingSection').style.display = 'none';
    btn.disabled = false;
  }
}

function renderResults(data) {
  const container = document.getElementById('domainResults');
  const available = data.results.filter(r => r.available === true).length;

  document.getElementById('resultsTitle').textContent =
    `${available} available domain${available !== 1 ? 's' : ''} for "${data.searched}"`;

  container.innerHTML = data.results.map(r => {
    const cls    = r.available === true ? 'avail' : r.available === false ? 'taken' : 'unknown';
    const label  = r.available === true ? '✓ Available' : r.available === false ? '✗ Taken' : '? Unknown';
    const links  = r.available !== false
      ? r.buy_links.map(l => `<a href="${l.url}" target="_blank" class="buy-link">${l.name} →</a>`).join('')
      : `<span style="font-size:12px;color:var(--text-muted)">Already registered</span>`;

    return `
      <div class="domain-row ${cls}">
        <div class="domain-name">${esc(r.domain)}</div>
        <span class="domain-status ${cls}">${label}</span>
        <div class="domain-buy-links">${links}</div>
      </div>`;
  }).join('');

  document.getElementById('resultsSection').style.display = 'block';
}

function showError(msg) {
  const el = document.getElementById('errorSection');
  el.textContent = '✗ ' + msg;
  el.style.display = 'block';
  document.getElementById('infoCards').style.display = 'grid';
}

function esc(str) {
  return String(str).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}
