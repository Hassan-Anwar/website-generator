/* Settings page JS */

function toggleVis(id) {
  const el = document.getElementById(id);
  if (!el) return;
  el.type = el.type === 'password' ? 'text' : 'password';
}

async function testKey(platform) {
  const resultEl = document.getElementById(`test_${platform}`);
  if (!resultEl) return;
  resultEl.className = 'test-result';
  resultEl.textContent = 'Testing…';
  resultEl.style.display = 'block';

  // Save current values first so the backend uses the latest inputs
  await _saveCurrentValues();

  try {
    const res = await fetch('/api/settings/test', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ platform }),
    });
    const data = await res.json();
    resultEl.className = `test-result ${data.ok ? 'ok' : 'fail'}`;
    resultEl.textContent = (data.ok ? '✓ ' : '✗ ') + data.message;
  } catch (err) {
    resultEl.className = 'test-result fail';
    resultEl.textContent = '✗ Network error — is the app running?';
  }
}

async function clearKey(settingsKey, inputId) {
  const input = document.getElementById(inputId);
  if (input) input.value = '';

  await fetch('/api/settings/clear-key', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ key: settingsKey }),
  });
  showToast('Key cleared.');
}

async function clearAllKeys() {
  if (!confirm('Clear all API keys? This cannot be undone.')) return;
  const ids = [
    ['anthropic', 'key_anthropic'],
    ['google_places', 'key_google_places'],
    ['shopify_domain', 'key_shopify_domain'],
    ['shopify_token', 'key_shopify_token'],
    ['webflow_token', 'key_webflow_token'],
    ['wix_api_key', 'key_wix_api_key'],
    ['wix_site_id', 'key_wix_site_id'],
  ];
  for (const [key, inputId] of ids) {
    const input = document.getElementById(inputId);
    if (input) input.value = '';
    await fetch('/api/settings/clear-key', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ key }),
    });
  }
  showToast('All keys cleared.');
}

async function resetPreferences() {
  if (!confirm('Reset all preferences to defaults?')) return;
  await fetch('/api/settings', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      preferences: {
        default_platform: 'framer',
        ai_model: 'claude-opus-4-5',
        auto_validate: true,
        default_business_name: '',
      },
    }),
  });
  showToast('Preferences reset — reloading…');
  setTimeout(() => location.reload(), 800);
}

async function saveSettings() {
  await _saveCurrentValues();
  showToast('Settings saved.');
}

async function _saveCurrentValues() {
  const payload = {
    api_keys: {
      anthropic:      _val('key_anthropic'),
      google_places:  _val('key_google_places'),
      shopify_domain: _val('key_shopify_domain'),
      shopify_token:  _val('key_shopify_token'),
      webflow_token:  _val('key_webflow_token'),
      wix_api_key:    _val('key_wix_api_key'),
      wix_site_id:    _val('key_wix_site_id'),
    },
    oauth: {
      shopify_client_id:      _val('oauth_shopify_client_id'),
      shopify_client_secret:  _val('oauth_shopify_client_secret'),
      webflow_client_id:      _val('oauth_webflow_client_id'),
      webflow_client_secret:  _val('oauth_webflow_client_secret'),
    },
    preferences: {
      default_platform:      _val('pref_default_platform'),
      ai_model:              _val('pref_ai_model'),
      auto_validate:         !!document.getElementById('pref_auto_validate')?.checked,
      default_business_name: _val('pref_default_business_name'),
    },
  };
  await fetch('/api/settings', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
}

function _val(id) {
  return document.getElementById(id)?.value?.trim() || '';
}

function showToast(msg) {
  const toast = document.getElementById('saveToast');
  toast.textContent = '✓ ' + msg;
  toast.style.display = 'block';
  setTimeout(() => { toast.style.display = 'none'; }, 2500);
}

// Highlight active sidebar link on scroll
function scrollTo(id) {
  document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  document.querySelectorAll('.sidebar-link').forEach(l => l.classList.remove('active'));
  document.querySelector(`.sidebar-link[href="#${id}"]`)?.classList.add('active');
}
