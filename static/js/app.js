/* ── State ── */
const state = {
  step: 1,
  business: null,
  platform: null,
  output: null,
};

/* ── DOM helpers ── */
const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

function showStep(n) {
  state.step = n;
  $$('.section').forEach((s) => s.classList.remove('active'));
  $(`#step${n}`).classList.add('active');
  updateStepIndicator(n);
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function updateStepIndicator(active) {
  $$('.step').forEach((el) => {
    const num = parseInt(el.dataset.step);
    el.classList.remove('active', 'done');
    if (num === active) el.classList.add('active');
    if (num < active) el.classList.add('done');
  });
  $$('.step-line').forEach((el) => {
    const num = parseInt(el.dataset.after);
    el.classList.toggle('done', num < active);
  });
}

/* ── Step 1: Search ── */
function initSearch() {
  const form = $('#searchForm');
  const input = $('#queryInput');
  const searchBtn = $('#searchBtn');
  const manualToggle = $('#manualToggle');
  const manualFields = $('#manualFields');

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const query = input.value.trim();
    if (!query) return;

    const useManual = !manualFields.classList.contains('hidden');
    if (useManual) {
      collectManualData();
      return;
    }

    setLoading(searchBtn, true, 'Searching…');
    clearAlert('searchAlert');

    try {
      const res = await fetch('/api/search', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query }),
      });
      const data = await res.json();

      if (data.error === 'NO_API_KEY') {
        showAlert('searchAlert', 'warning',
          '⚠️ No Google Places API key found. <button class="toggle-link" onclick="showManualEntry()">Enter business details manually →</button>');
      } else if (data.error === 'NOT_FOUND') {
        showAlert('searchAlert', 'warning',
          '⚠️ Business not found. Try a different search, or <button class="toggle-link" onclick="showManualEntry()">enter details manually →</button>');
      } else if (data.error) {
        showAlert('searchAlert', 'error', `Error: ${data.error}`);
      } else {
        state.business = data.business;
        renderPreview();
        showStep(2);
      }
    } catch (err) {
      showAlert('searchAlert', 'error', 'Network error. Please try again.');
    } finally {
      setLoading(searchBtn, false, '<span>🔍</span> Search');
    }
  });

  manualToggle.addEventListener('click', showManualEntry);
}

function showManualEntry() {
  const manualFields = $('#manualFields');
  const manualToggle = $('#manualToggle');
  const queryInput = $('#queryInput');

  manualFields.classList.remove('hidden');
  manualToggle.style.display = 'none';
  queryInput.placeholder = 'Business name (for reference)';
  clearAlert('searchAlert');
}

function collectManualData() {
  const name = $('#manualName').value.trim();
  if (!name) {
    showAlert('searchAlert', 'error', 'Please enter at least a business name.');
    return;
  }

  const hoursRaw = $('#manualHours').value.trim();

  state.business = {
    name,
    types: [($('#manualType').value || 'business').toLowerCase().replace(/\s+/g, '_')],
    description: $('#manualDesc').value.trim(),
    address: $('#manualAddress').value.trim(),
    phone: $('#manualPhone').value.trim(),
    website: $('#manualWebsite').value.trim(),
    hours: hoursRaw ? hoursRaw.split('\n').map((l) => l.trim()).filter(Boolean) : [],
    rating: 0,
    review_count: 0,
    reviews: [],
    photos: [],
  };

  renderPreview();
  showStep(2);
}

/* ── Step 2: Preview ── */
function renderPreview() {
  const b = state.business;
  const container = $('#previewContent');

  const stars = b.rating ? '★'.repeat(Math.round(b.rating)) + '☆'.repeat(5 - Math.round(b.rating)) : '—';
  const hoursHtml = b.hours && b.hours.length
    ? b.hours.map((h) => `<div style="font-size:13px;color:var(--text-muted)">${h}</div>`).join('')
    : '<span style="color:var(--text-muted)">Not available</span>';

  const reviewsHtml = b.reviews && b.reviews.length
    ? b.reviews.slice(0, 2).map((r) => `
        <div class="review-card">
          <p>"${r.text.substring(0, 150)}${r.text.length > 150 ? '…' : ''}"</p>
          <div class="review-author">— ${r.author} &nbsp; ${'★'.repeat(r.rating)}</div>
        </div>`).join('')
    : '<div class="text-muted" style="font-size:13px">No reviews available</div>';

  container.innerHTML = `
    <div class="preview-grid">
      <div class="preview-item" style="grid-column: 1 / -1">
        <label>Business Name</label>
        <div class="val large">${b.name}</div>
      </div>
      <div class="preview-item">
        <label>Type</label>
        <div class="val">${humaniseTypes(b.types)}</div>
      </div>
      <div class="preview-item">
        <label>Rating</label>
        <div class="val"><span class="rating-stars">${stars}</span> ${b.rating ? `${b.rating} (${b.review_count} reviews)` : '—'}</div>
      </div>
      <div class="preview-item">
        <label>Address</label>
        <div class="val">${b.address || '—'}</div>
      </div>
      <div class="preview-item">
        <label>Phone</label>
        <div class="val">${b.phone || '—'}</div>
      </div>
      ${b.website ? `<div class="preview-item">
        <label>Existing Website</label>
        <div class="val"><a href="${b.website}" target="_blank" style="color:var(--accent)">${b.website}</a></div>
      </div>` : ''}
      ${b.description ? `<div class="preview-item" style="grid-column: 1 / -1">
        <label>Description</label>
        <div class="val" style="font-size:14px">${b.description}</div>
      </div>` : ''}
      <div class="preview-item" style="grid-column: 1 / -1">
        <label>Opening Hours</label>
        <div class="val">${hoursHtml}</div>
      </div>
    </div>

    ${b.reviews && b.reviews.length ? `
      <div style="margin-bottom: 20px">
        <div style="font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:0.5px;color:var(--text-muted);margin-bottom:8px">Top Reviews</div>
        ${reviewsHtml}
      </div>` : ''}

    <div class="alert alert-info" style="margin-bottom:0">
      ℹ️ Does this look right? If anything is wrong, go back and search again or enter details manually.
    </div>
  `;
}

function humaniseTypes(types) {
  if (!types || !types.length) return 'Business';
  const map = {
    restaurant: 'Restaurant', cafe: 'Café', bakery: 'Bakery',
    hair_care: 'Hair Salon', beauty_salon: 'Beauty Salon',
    gym: 'Gym / Fitness', health: 'Health & Wellness',
    dentist: 'Dental Practice', doctor: 'Medical Practice',
    lawyer: 'Law Firm', clothing_store: 'Clothing Store',
    shoe_store: 'Shoe Store', electronics_store: 'Electronics Store',
    jewelry_store: 'Jewellery Store', pet_store: 'Pet Store',
    florist: 'Florist', hotel: 'Hotel', spa: 'Spa',
    real_estate_agency: 'Real Estate',
  };
  for (const t of types) {
    if (map[t]) return map[t];
  }
  return types[0].replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
}

/* ── Step 3: Platform ── */
const PLATFORMS = [
  {
    id: 'shopify',
    emoji: '🛍️',
    name: 'Shopify',
    desc: 'Best for product-based stores. Powerful ecommerce with payments, inventory & shipping built in.',
    badge: 'eCommerce',
    badgeClass: 'badge-ecom',
  },
  {
    id: 'wix_ecommerce',
    emoji: '🏪',
    name: 'Wix eCommerce',
    desc: 'All-in-one website builder with an integrated store. Great for small shops that want simplicity.',
    badge: 'eCommerce',
    badgeClass: 'badge-ecom',
  },
  {
    id: 'wix',
    emoji: '🌐',
    name: 'Wix',
    desc: 'Easy drag-and-drop website builder. Perfect for service businesses, restaurants & local stores.',
    badge: 'Service / Info',
    badgeClass: 'badge-service',
  },
  {
    id: 'webflow',
    emoji: '⚡',
    name: 'Webflow',
    desc: 'Design-code hybrid with CMS power. Ideal for professional service sites with custom layouts.',
    badge: 'Service / Info',
    badgeClass: 'badge-service',
  },
  {
    id: 'framer',
    emoji: '🎨',
    name: 'Framer',
    desc: 'Premium, animation-first websites. Perfect for creative studios, agencies & luxury brands.',
    badge: 'Creative / Premium',
    badgeClass: 'badge-creative',
  },
];

function renderPlatforms() {
  const grid = $('#platformGrid');
  grid.innerHTML = PLATFORMS.map((p) => `
    <div class="platform-card ${state.platform === p.id ? 'selected' : ''}"
         onclick="selectPlatform('${p.id}')"
         data-id="${p.id}">
      <div class="platform-logo">${p.emoji}</div>
      <div class="platform-name">${p.name}</div>
      <div class="platform-desc">${p.desc}</div>
      <span class="platform-badge ${p.badgeClass}">${p.badge}</span>
    </div>
  `).join('');
}

function selectPlatform(id) {
  state.platform = id;
  $$('.platform-card').forEach((c) => {
    c.classList.toggle('selected', c.dataset.id === id);
  });
  $('#generateBtn').disabled = false;
}

/* ── Step 4: Generate ── */
async function generate() {
  if (!state.platform || !state.business) return;

  const btn = $('#generateBtn');
  setLoading(btn, true, 'Generating…');

  try {
    const res = await fetch('/api/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ business: state.business, platform: state.platform }),
    });
    const data = await res.json();

    if (data.error) {
      showAlert('platformAlert', 'error', `Generation failed: ${data.error}`);
      return;
    }

    state.output = data.output;
    renderOutput(data.output, data.platform);
    showStep(4);
  } catch (err) {
    showAlert('platformAlert', 'error', 'Network error. Please try again.');
  } finally {
    setLoading(btn, false, '✨ Generate Setup Guide');
  }
}

function renderOutput(text, platformId) {
  const platform = PLATFORMS.find((p) => p.id === platformId);
  $('#outputTitle').textContent = `${platform ? platform.emoji + ' ' : ''}${platform ? platform.name : ''} Setup Guide`;
  $('#outputSubtitle').textContent = `${state.business.name}`;
  $('#outputPre').textContent = text;
}

/* ── Copy & Download ── */
function copyOutput() {
  if (!state.output) return;
  navigator.clipboard.writeText(state.output).then(() => {
    const btn = $('#copyBtn');
    const orig = btn.textContent;
    btn.textContent = '✓ Copied!';
    btn.style.background = 'var(--success)';
    setTimeout(() => {
      btn.textContent = orig;
      btn.style.background = '';
    }, 2000);
  });
}

function downloadOutput() {
  if (!state.output) return;
  const platform = PLATFORMS.find((p) => p.id === state.platform);
  const name = (state.business?.name || 'business').replace(/\s+/g, '-').toLowerCase();
  const filename = `${name}-${platform?.id || 'setup'}.md`;
  const blob = new Blob([state.output], { type: 'text/markdown' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

function startOver() {
  state.step = 1;
  state.business = null;
  state.platform = null;
  state.output = null;
  $('#queryInput').value = '';
  $('#searchBtn').disabled = false;
  clearAlert('searchAlert');
  clearAlert('platformAlert');
  const manualFields = $('#manualFields');
  manualFields.classList.add('hidden');
  $('#manualToggle').style.display = '';
  $('#queryInput').placeholder = 'e.g. "Toni & Guy London" or paste a Google Maps URL';
  showStep(1);
}

/* ── Alert helpers ── */
function showAlert(id, type, html) {
  const el = $(`#${id}`);
  if (!el) return;
  el.className = `alert alert-${type}`;
  el.innerHTML = html;
  el.style.display = 'flex';
}

function clearAlert(id) {
  const el = $(`#${id}`);
  if (el) el.style.display = 'none';
}

/* ── Button loading ── */
function setLoading(btn, loading, label) {
  btn.disabled = loading;
  btn.innerHTML = loading
    ? `<span class="spinner"></span> ${label}`
    : label;
}

/* ── Init ── */
document.addEventListener('DOMContentLoaded', () => {
  initSearch();
  renderPlatforms();
  showStep(1);

  // Step nav buttons
  $('#confirmBtn').addEventListener('click', () => {
    renderPlatforms();
    showStep(3);
  });
  $('#backToSearch').addEventListener('click', () => showStep(1));
  $('#backToPreview').addEventListener('click', () => showStep(2));
  $('#generateBtn').addEventListener('click', generate);
  $('#copyBtn').addEventListener('click', copyOutput);
  $('#downloadBtn').addEventListener('click', downloadOutput);
  $('#startOverBtn').addEventListener('click', startOver);
});
