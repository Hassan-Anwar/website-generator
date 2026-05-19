/* ════════════════════════════════════════
   Website Creator — Frontend Logic v2
   ════════════════════════════════════════ */

/* ── Data ─────────────────────────────────────────────────────────────────── */

const WEBSITE_TYPES = [
  {
    id: 'store',
    emoji: '🛍️',
    name: 'Online Store',
    desc: 'Sell products or services online',
    examples: ['Fashion brand', 'Coffee subscription', 'Electronics shop'],
    platforms: ['shopify', 'wix_ecommerce'],
    descHint: 'e.g. I run an online clothing brand called "Sonder Studio". We sell minimalist, sustainable everyday wear for women — basics done beautifully. Our collections include tops, knitwear, and outerwear in neutral palettes.',
    exampleChips: ['👗 Clothing Brand', '☕ Subscription Box', '📱 Electronics'],
  },
  {
    id: 'portfolio',
    emoji: '🎨',
    name: 'Portfolio',
    desc: 'Showcase your work, art, or creative projects',
    examples: ['Photographer', 'Designer', 'Illustrator'],
    platforms: ['webflow', 'framer', 'wix'],
    descHint: 'e.g. I\'m a freelance photographer called "Luna Captures". I specialise in weddings and editorial shoots across London. I want to show my portfolio and let clients get in touch.',
    exampleChips: ['📸 Photographer', '🖌️ Designer', '🎬 Videographer'],
  },
  {
    id: 'local',
    emoji: '📍',
    name: 'Local Business',
    desc: 'Restaurant, salon, gym, clinic, or local service',
    examples: ['Restaurant', 'Hair salon', 'Dental clinic'],
    platforms: ['wix', 'webflow', 'framer'],
    descHint: 'e.g. My business is called \'Brew & Co\', a specialty coffee shop in Manchester. We serve single-origin espresso drinks, homemade pastries, and offer a quiet work-from-café membership.',
    exampleChips: ['☕ Coffee Shop', '💇 Hair Salon', '🏋️ Gym', '⚖️ Law Firm'],
  },
  {
    id: 'blog',
    emoji: '✍️',
    name: 'Blog / Magazine',
    desc: 'Share articles, news, or personal content',
    examples: ['Tech blog', 'Recipe site', 'News portal'],
    platforms: ['webflow', 'wix', 'framer'],
    descHint: 'e.g. My blog is called "Stack & Sip" — I write about productivity tools and coffee. I post 3 times a week and want a clean, readable site with email sign-up and social sharing.',
    exampleChips: ['💻 Tech Blog', '🍳 Food Blog', '📰 News Site'],
  },
  {
    id: 'agency',
    emoji: '💼',
    name: 'Agency / Professional',
    desc: 'Consulting, law, accounting, or B2B services',
    examples: ['Marketing agency', 'Law firm', 'Accountant'],
    platforms: ['webflow', 'framer', 'wix', 'shopify'],
    descHint: 'e.g. I\'m a solicitor running my own practice called "Anwar Legal". I specialise in employment law and personal injury claims. My clients are individuals, not businesses. I offer free initial consultations.',
    exampleChips: ['⚖️ Law Firm', '📊 Consultancy', '🏢 Agency'],
  },
  {
    id: 'other',
    emoji: '🌐',
    name: 'Something Else',
    desc: 'Landing page, event, nonprofit, or community',
    examples: ['Product launch', 'Event page', 'Nonprofit'],
    platforms: ['webflow', 'framer', 'wix', 'shopify', 'wix_ecommerce'],
    descHint: 'e.g. Describe your website or project in as much detail as possible — what it is, who it\'s for, and what you want visitors to do.',
    exampleChips: ['🚀 Product Launch', '🎪 Event', '❤️ Nonprofit'],
  },
];

const PLATFORMS = [
  {
    id: 'shopify',
    emoji: '🛍️',
    name: 'Shopify',
    tagline: 'The #1 eCommerce platform',
    desc: 'Creates pages, products & collections on your store.',
    price: 'From $29/mo',
    ease: 4,
    bestFor: 'Online stores, product catalogues',
    capability: 'Goes live on your store',
    capClass: 'cap-live',
    needsCreds: true,
    types: ['store', 'agency', 'other'],
    examples: [
      { name: 'Fashion brand', desc: 'Product catalogue + collections + blog' },
      { name: 'Subscription box', desc: 'Recurring billing & customer accounts' },
      { name: 'B2B wholesale', desc: 'Wholesale pricing & custom checkout' },
    ],
    pros: ['Powerful inventory management', 'Built-in payment processing', 'Huge app ecosystem'],
    cons: ['Monthly fee required', 'Transaction fees on third-party payments'],
  },
  {
    id: 'wix_ecommerce',
    emoji: '🏪',
    name: 'Wix eCommerce',
    tagline: 'Drag-and-drop store builder',
    desc: 'Creates pages and product catalogue on your Wix site.',
    price: 'From $17/mo',
    ease: 5,
    bestFor: 'Small shops, artists selling work',
    capability: 'Goes live on Wix',
    capClass: 'cap-live',
    needsCreds: true,
    types: ['store', 'other'],
    examples: [
      { name: 'Artist shop', desc: 'Sell prints, digital art, originals' },
      { name: 'Local bakery', desc: 'Orders, delivery, click & collect' },
      { name: 'Handmade crafts', desc: 'Small-batch product shop' },
    ],
    pros: ['Easiest to use', 'All-in-one (hosting included)', 'No coding needed'],
    cons: ['Less flexible than Shopify', 'Harder to migrate away from'],
  },
  {
    id: 'wix',
    emoji: '🌐',
    name: 'Wix',
    tagline: 'Build any site visually',
    desc: 'Creates and structures pages on your existing Wix site.',
    price: 'Free / From $17/mo',
    ease: 5,
    bestFor: 'Small businesses, local services',
    capability: 'Goes live on Wix',
    capClass: 'cap-live',
    needsCreds: true,
    types: ['local', 'blog', 'portfolio', 'agency', 'other'],
    examples: [
      { name: 'Restaurant', desc: 'Menu, gallery, bookings page' },
      { name: 'Hair salon', desc: 'Services, team, book online' },
      { name: 'Yoga studio', desc: 'Schedule, classes, contact' },
    ],
    pros: ['Very easy to use', 'Free tier available', 'Good templates'],
    cons: ['Can\'t change template after publish', 'Less developer-friendly'],
  },
  {
    id: 'webflow',
    emoji: '⚡',
    name: 'Webflow',
    tagline: 'Professional design platform',
    desc: 'Creates pages and CMS collections on your Webflow project.',
    price: 'From $14/mo',
    ease: 3,
    bestFor: 'Designers, agencies, complex sites',
    capability: 'Goes live on Webflow',
    capClass: 'cap-live',
    needsCreds: true,
    types: ['portfolio', 'agency', 'blog', 'local', 'other'],
    examples: [
      { name: 'Design agency', desc: 'Portfolio, case studies, services' },
      { name: 'SaaS marketing site', desc: 'Features, pricing, blog' },
      { name: 'Magazine / blog', desc: 'CMS-driven content site' },
    ],
    pros: ['Pixel-perfect design control', 'Clean, exportable code', 'Powerful CMS'],
    cons: ['Steeper learning curve', 'More expensive at scale'],
  },
  {
    id: 'framer',
    emoji: '🎨',
    name: 'Framer / HTML',
    tagline: 'Download ready-to-host files',
    desc: 'Generates a complete 4-page website — download and host anywhere.',
    price: 'Free (you host it)',
    ease: 5,
    bestFor: 'Anyone who wants full file ownership',
    capability: 'Download as ZIP',
    capClass: 'cap-download',
    needsCreds: false,
    types: ['portfolio', 'local', 'blog', 'agency', 'store', 'other'],
    examples: [
      { name: 'Landing page', desc: 'Deploy to Netlify or GitHub Pages in minutes' },
      { name: 'Portfolio', desc: 'Own your files, host anywhere' },
      { name: 'Business site', desc: '4-page responsive website, no account needed' },
    ],
    pros: ['No monthly fees', 'You own the files', 'Host anywhere (Netlify, GitHub, etc.)'],
    cons: ['No built-in CMS', 'Manual updates needed'],
  },
];

const MOODS = [
  {
    id: 'minimal',
    name: 'Minimal',
    desc: 'Clean, airy, lots of white space',
    swatches: ['#f8f8f8', '#e0e0e0', '#1a1a1a'],
    fonts: [
      { heading: 'Inter', body: 'DM Sans', preview: 'Aa' },
      { heading: 'Helvetica Neue', body: 'Inter', preview: 'Aa' },
    ],
    palettes: [
      { name: 'Pure White', colors: ['#ffffff', '#f4f4f4', '#1a1a1a', '#666666'] },
      { name: 'Soft Grey', colors: ['#fafafa', '#e8e8e8', '#2d2d2d', '#888888'] },
      { name: 'Warm White', colors: ['#fdfcf8', '#f0ece0', '#2c2416', '#7a6a50'] },
    ],
  },
  {
    id: 'bold',
    name: 'Bold',
    desc: 'High contrast, strong typography',
    swatches: ['#0a0a0a', '#ff2d55', '#ffffff'],
    fonts: [
      { heading: 'Space Grotesk', body: 'Inter', preview: 'Aa' },
      { heading: 'Oswald', body: 'Source Sans Pro', preview: 'Aa' },
    ],
    palettes: [
      { name: 'Electric Red', colors: ['#0a0a0a', '#ff2d55', '#ffffff', '#ff6b8a'] },
      { name: 'Urban Amber', colors: ['#111827', '#f59e0b', '#ffffff', '#fbbf24'] },
      { name: 'Cyber Green', colors: ['#030712', '#00ff88', '#ffffff', '#00d4aa'] },
    ],
  },
  {
    id: 'luxury',
    name: 'Luxury',
    desc: 'Gold accents, refined elegance',
    swatches: ['#0d0d0d', '#c9a84c', '#f5f0e8'],
    fonts: [
      { heading: 'Playfair Display', body: 'Lato', preview: 'Aa' },
      { heading: 'Cormorant Garamond', body: 'Raleway', preview: 'Aa' },
    ],
    palettes: [
      { name: 'Gold & Black', colors: ['#0d0d0d', '#c9a84c', '#f5f0e8', '#e8d5a3'] },
      { name: 'Champagne', colors: ['#1a1209', '#d4a853', '#faf6ee', '#b8973d'] },
      { name: 'Ivory & Rose', colors: ['#1a0a0a', '#c5826c', '#faf0eb', '#e8b4a0'] },
    ],
  },
  {
    id: 'playful',
    name: 'Playful',
    desc: 'Vibrant, friendly, rounded shapes',
    swatches: ['#6c63ff', '#ff6584', '#43e97b'],
    fonts: [
      { heading: 'Nunito', body: 'Poppins', preview: 'Aa' },
      { heading: 'Fredoka One', body: 'Nunito', preview: 'Aa' },
    ],
    palettes: [
      { name: 'Candy', colors: ['#6c63ff', '#ff6584', '#43e97b', '#ffd700'] },
      { name: 'Sunset', colors: ['#ff6b6b', '#feca57', '#48dbfb', '#ff9ff3'] },
      { name: 'Pop Art', colors: ['#5f27cd', '#ff9f43', '#00d2d3', '#ff6b81'] },
    ],
  },
  {
    id: 'corporate',
    name: 'Corporate',
    desc: 'Professional, trustworthy, structured',
    swatches: ['#1a3a5c', '#2196f3', '#f5f7fa'],
    fonts: [
      { heading: 'Inter', body: 'Roboto', preview: 'Aa' },
      { heading: 'Source Sans Pro', body: 'Open Sans', preview: 'Aa' },
    ],
    palettes: [
      { name: 'Ocean Blue', colors: ['#1a3a5c', '#2196f3', '#f5f7fa', '#90caf9'] },
      { name: 'Slate', colors: ['#1e293b', '#3b82f6', '#f8fafc', '#94a3b8'] },
      { name: 'Navy', colors: ['#0f172a', '#6366f1', '#f1f5f9', '#a5b4fc'] },
    ],
  },
  {
    id: 'natural',
    name: 'Natural',
    desc: 'Earthy tones, organic warmth',
    swatches: ['#2d5016', '#8fbe00', '#f5e6c8'],
    fonts: [
      { heading: 'Lora', body: 'Source Sans Pro', preview: 'Aa' },
      { heading: 'Merriweather', body: 'Open Sans', preview: 'Aa' },
    ],
    palettes: [
      { name: 'Forest', colors: ['#2d5016', '#8fbe00', '#f5e6c8', '#6b9e35'] },
      { name: 'Earth', colors: ['#4a3728', '#c17f24', '#faf0e6', '#d4956a'] },
      { name: 'Sage', colors: ['#3d5a47', '#7fb08a', '#f4f8f0', '#a8c8b0'] },
    ],
  },
];

const SEO_ITEMS = [
  { text: 'Meta description set', done: true },
  { text: 'Page titles include business name', done: true },
  { text: 'Hero text includes target keywords', done: true },
  { text: 'Submit sitemap to Google Search Console', done: false, link: 'https://search.google.com/search-console' },
  { text: 'Connect Google Analytics', done: false, link: 'https://analytics.google.com' },
  { text: 'Add your business to Google My Business', done: false, link: 'https://business.google.com' },
  { text: 'Optimise images with descriptive alt text', done: false },
  { text: 'Get at least 5 backlinks from relevant sites', done: false },
];

/* ── State ─────────────────────────────────────────────────────────────────── */
const state = {
  step: 1,
  websiteType: null,
  description: '',
  logoDataUrl: null,
  platform: null,
  style: { mood: null, paletteIndex: 0, fontIndex: 0 },
  credentials: {},
  result: null,
  buildId: null,
};

/* ── DOM helpers ────────────────────────────────────────────────────────────── */
const $ = (s) => document.querySelector(s);
const $$ = (s) => document.querySelectorAll(s);

function showStep(n) {
  state.step = n;
  $$('.section').forEach((el) => el.classList.remove('active'));
  $(`#step${n}`).classList.add('active');
  $$('.step').forEach((el) => {
    const num = parseInt(el.dataset.step);
    el.classList.remove('active', 'done');
    if (num === n) el.classList.add('active');
    if (num < n) el.classList.add('done');
  });
  $$('.step-line').forEach((el) => {
    el.classList.toggle('done', parseInt(el.dataset.after) < n);
  });
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

/* ── Step 1: Website Type ───────────────────────────────────────────────────── */
function renderTypeGrid() {
  const grid = $('#typeGrid');
  grid.innerHTML = WEBSITE_TYPES.map((t) => `
    <div class="type-card ${state.websiteType === t.id ? 'selected' : ''}"
         onclick="selectType('${t.id}')" data-id="${t.id}">
      <div class="type-emoji">${t.emoji}</div>
      <div class="type-name">${t.name}</div>
      <div class="type-desc">${t.desc}</div>
      <div class="type-examples">${t.examples.map(e => `<span>${e}</span>`).join('')}</div>
    </div>`
  ).join('');
}

function selectType(id) {
  state.websiteType = id;
  $$('.type-card').forEach((c) => c.classList.toggle('selected', c.dataset.id === id));

  // Auto-advance after short delay for snappy UX
  setTimeout(() => goStep2(), 280);
}

/* ── Step 2: Describe ───────────────────────────────────────────────────────── */
function goStep2() {
  const t = WEBSITE_TYPES.find((t) => t.id === state.websiteType);
  if (!t) { showAlert('step1Alert', 'warning', '⚠️ Please select a website type first.'); return; }
  clearAlert('step1Alert');

  // Update subtitle and placeholder
  $('#step2Subtitle').textContent = `Tell us about your ${t.name.toLowerCase()} — name, description, and what makes it special.`;
  $('#descInput').placeholder = t.descHint;

  // Update example chips
  const chips = $('#exampleChips');
  chips.innerHTML = `<span class="chip-label">Try an example:</span>` +
    t.exampleChips.map((label, i) =>
      `<button class="chip" onclick="useExample(${i})">${label}</button>`
    ).join('');

  // Pre-fill if we have a saved description
  if (state.description) $('#descInput').value = state.description;
  updateCharCount();
  showStep(2);
}

function useExample(i) {
  const t = WEBSITE_TYPES.find((t) => t.id === state.websiteType);
  if (!t) return;
  // Use the type's hint text as example
  const examples = {
    store: [
      "My business is called 'Sonder Studio'. We sell minimalist, sustainable everyday wear for women — basics done beautifully. Our collections include tops, knitwear, and outerwear in neutral palettes.",
      "I run a premium coffee subscription called 'Origin & Co'. We source single-origin beans from Ethiopia, Colombia, and Guatemala and deliver freshly roasted bags every two weeks.",
      "My electronics store is called 'Volta'. We sell refurbished smartphones, laptops, and accessories at fair prices with a 12-month warranty on everything.",
    ],
    portfolio: [
      "I'm a freelance photographer called 'Luna Captures'. I specialise in weddings and editorial shoots across London. Clients love my natural, documentary-style approach.",
      "My design studio is called 'Craft & Co'. We create brand identities, websites, and print materials for independent businesses across the UK.",
      "I'm a freelance videographer called 'Frame by Frame'. I shoot brand films, events, and social content for startups and creative brands.",
    ],
    local: [
      "My business is called 'Brew & Co', a specialty coffee shop in Manchester. We serve single-origin espresso drinks, homemade pastries, and offer a quiet work-from-café membership.",
      "My business is called 'Lumière', a luxury hair salon in London's Notting Hill. We specialise in balayage, colour correction, and precision cuts.",
      "My gym is called 'APEX', a boutique fitness studio in Birmingham. We offer CrossFit classes, personal training, and nutrition coaching.",
    ],
    blog: [
      "My blog is called 'Stack & Sip'. I write about productivity tools, note-taking apps, and the best coffees to drink while you work. I post 3x a week.",
      "My food blog is called 'Simple & Seasonal'. I share easy, healthy recipes using seasonal ingredients, with a focus on Mediterranean cooking.",
      "My tech news site is called 'The Kernel'. I cover AI, startups, and developer tools for a technically literate audience.",
    ],
    agency: [
      "I'm a solicitor running my own practice called 'Anwar Legal'. I specialise in employment law and personal injury claims. I offer free initial consultations.",
      "My marketing agency is called 'Signal'. We help e-commerce brands scale their paid social and email channels. Based in London, working globally.",
      "My accounting firm is called 'Clear Books'. We serve freelancers and small businesses with monthly bookkeeping, tax returns, and financial advice.",
    ],
    other: [
      "I'm launching a productivity app called 'Focus'. It's a Pomodoro timer with AI-powered task prioritisation. I need a landing page that explains the features and captures early sign-ups.",
      "I'm organising a design conference called 'Craft Conf' in Dublin this October. I need an event page with schedule, speakers, and ticket booking.",
      "My nonprofit is called 'Feed Forward'. We redistribute surplus food from restaurants to local shelters. I need a site that explains our mission and lets people volunteer or donate.",
    ],
  };
  const pool = examples[state.websiteType] || [];
  if (pool[i]) {
    $('#descInput').value = pool[i];
    updateCharCount();
  }
}

function updateCharCount() {
  const len = $('#descInput').value.length;
  $('#charCount').textContent = len;
}

/* ── Google Maps auto-fill ────────────────────────────────────────────────── */
async function searchPlace() {
  const query = $('#placeSearch').value.trim();
  if (!query) return;
  const btn = $('#placeSearchBtn');
  const status = $('#searchStatus');
  btn.disabled = true;
  btn.textContent = 'Searching…';
  status.textContent = '';
  status.className = 'search-status';

  try {
    const res = await fetch('/api/search', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query }),
    });
    const data = await res.json();

    if (data.error === 'NO_API_KEY') {
      status.textContent = '⚠️ Add a Google Places API key in Settings to use auto-fill.';
      status.className = 'search-status warn';
      return;
    }
    if (data.error === 'NOT_FOUND' || !data.business) {
      status.textContent = '✗ Business not found — try a more specific name or address.';
      status.className = 'search-status fail';
      return;
    }

    const b = data.business;
    let desc = `My business is called '${b.name}'.`;
    if (b.description) desc += ` ${b.description}`;
    if (b.address) desc += ` Located at ${b.address}.`;
    if (b.phone) desc += ` Phone: ${b.phone}.`;
    if (b.rating && b.review_count) desc += ` We have a ${b.rating}-star rating from ${b.review_count} Google reviews.`;
    if (b.hours && b.hours.length) desc += ` Opening hours: ${b.hours.slice(0, 3).join(', ')}.`;

    $('#descInput').value = desc;
    updateCharCount();
    status.textContent = `✓ Auto-filled from Google: ${b.name}`;
    status.className = 'search-status ok';
  } catch {
    status.textContent = '✗ Search failed. Try again.';
    status.className = 'search-status fail';
  } finally {
    btn.disabled = false;
    btn.textContent = 'Auto-fill';
  }
}

/* ── Logo upload ────────────────────────────────────────────────────────────── */
function handleLogoUpload(event) {
  const file = event.target.files[0];
  if (!file) return;
  if (file.size > 2 * 1024 * 1024) {
    alert('Logo must be under 2 MB.');
    return;
  }
  const reader = new FileReader();
  reader.onload = (e) => {
    state.logoDataUrl = e.target.result;
    $('#logoFileName').textContent = file.name;
    $('#logoRemoveBtn').style.display = 'inline-flex';
  };
  reader.readAsDataURL(file);
}

function removeLogo() {
  state.logoDataUrl = null;
  $('#logoInput').value = '';
  $('#logoFileName').textContent = 'No file chosen';
  $('#logoRemoveBtn').style.display = 'none';
}

/* ── Step 3: Platform ────────────────────────────────────────────────────────── */
function goStep3() {
  const desc = $('#descInput').value.trim();
  if (desc.length < 15) {
    showAlert('step2Alert', 'warning', '⚠️ Please write a bit more about your business (at least a sentence).');
    return;
  }
  clearAlert('step2Alert');
  state.description = desc;
  renderPlatforms();
  showStep(3);
}

function renderPlatforms() {
  const type = state.websiteType;
  const filtered = PLATFORMS.filter((p) => !type || p.types.includes(type));
  const all = filtered.length < 3 ? PLATFORMS : filtered; // fallback to all if too few

  const grid = $('#platformGrid');
  grid.innerHTML = all.map((p) => `
    <div class="platform-card ${state.platform === p.id ? 'selected' : ''}"
         onclick="selectPlatform('${p.id}')" data-id="${p.id}">
      <div class="plat-top">
        <div class="platform-logo">${p.emoji}</div>
        <div style="flex:1;min-width:0">
          <div class="platform-name">${p.name}</div>
          <div class="platform-tagline">${p.tagline}</div>
        </div>
      </div>
      <div class="platform-desc">${p.desc}</div>
      <div class="plat-meta">
        <span class="plat-price">💰 ${p.price}</span>
        <span class="plat-ease">Ease: ${'●'.repeat(p.ease)}${'○'.repeat(5-p.ease)}</span>
      </div>
      <div class="plat-best">Best for: <strong>${p.bestFor}</strong></div>
      <div class="plat-footer">
        <span class="platform-capability ${p.capClass}">${p.capability}</span>
        <button class="btn-examples" onclick="event.stopPropagation();openExamples('${p.id}')">
          See examples →
        </button>
      </div>
    </div>`
  ).join('');
}

function selectPlatform(id) {
  state.platform = id;
  $$('.platform-card').forEach((c) => c.classList.toggle('selected', c.dataset.id === id));
  $('#step3Next').disabled = false;
}

/* ── Examples modal ─────────────────────────────────────────────────────────── */
function openExamples(platformId) {
  const p = PLATFORMS.find((p) => p.id === platformId);
  if (!p) return;

  $('#modalPlatformName').innerHTML = `${p.emoji} ${p.name} <span style="font-size:13px;font-weight:400;color:var(--text-muted)">— ${p.tagline}</span>`;

  const prosHtml = p.pros.map((x) => `<li>✓ ${x}</li>`).join('');
  const consHtml = p.cons.map((x) => `<li>✗ ${x}</li>`).join('');
  const exHtml = p.examples.map((e) => `
    <div class="modal-example">
      <div class="modal-example-name">${e.name}</div>
      <div class="modal-example-desc">${e.desc}</div>
    </div>`).join('');

  $('#modalBody').innerHTML = `
    <div class="modal-meta-row">
      <div class="modal-meta-item"><span class="mmi-label">Price</span><span class="mmi-val">${p.price}</span></div>
      <div class="modal-meta-item"><span class="mmi-label">Ease of use</span><span class="mmi-val">${'★'.repeat(p.ease)}${'☆'.repeat(5-p.ease)}</span></div>
      <div class="modal-meta-item"><span class="mmi-label">Best for</span><span class="mmi-val">${p.bestFor}</span></div>
    </div>
    <div class="modal-two-col">
      <div>
        <div class="modal-section-title">What we create</div>
        ${exHtml}
      </div>
      <div>
        <div class="modal-section-title">Pros</div>
        <ul class="modal-pros">${prosHtml}</ul>
        <div class="modal-section-title" style="margin-top:12px">Cons</div>
        <ul class="modal-cons">${consHtml}</ul>
      </div>
    </div>
    <div style="margin-top:16px;padding-top:16px;border-top:1px solid var(--border)">
      <button class="btn btn-primary" style="width:100%" onclick="selectPlatform('${p.id}');closeExamplesModal()">
        Choose ${p.name} →
      </button>
    </div>`;

  $('#examplesModal').classList.add('open');
}

function closeExamplesModal(event) {
  if (!event || event.target === $('#examplesModal') || event.target.classList.contains('modal-close')) {
    $('#examplesModal').classList.remove('open');
  }
}

/* ── Step 4: Style ─────────────────────────────────────────────────────────── */
function goStep4() {
  if (!state.platform) return;
  renderMoods();
  showStep(4);
}

function renderMoods() {
  const grid = $('#moodGrid');
  grid.innerHTML = MOODS.map((m) => `
    <div class="mood-card ${state.style.mood === m.id ? 'selected' : ''}"
         onclick="selectMood('${m.id}')" data-id="${m.id}">
      <div class="mood-swatches">
        ${m.swatches.map((c) => `<span class="mood-swatch" style="background:${c}"></span>`).join('')}
      </div>
      <div class="mood-name">${m.name}</div>
      <div class="mood-desc">${m.desc}</div>
    </div>`
  ).join('');
}

function selectMood(id) {
  state.style.mood = id;
  state.style.paletteIndex = 0;
  state.style.fontIndex = 0;
  $$('.mood-card').forEach((c) => c.classList.toggle('selected', c.dataset.id === id));

  const mood = MOODS.find((m) => m.id === id);

  // Render palettes
  const pg = $('#paletteGrid');
  pg.innerHTML = mood.palettes.map((p, i) => `
    <div class="palette-card ${i === 0 ? 'selected' : ''}" onclick="selectPalette(${i})" data-idx="${i}">
      <div class="palette-swatches">
        ${p.colors.map((c) => `<span class="pal-swatch" style="background:${c}"></span>`).join('')}
      </div>
      <div class="palette-name">${p.name}</div>
    </div>`
  ).join('');
  $('#paletteSection').style.display = 'block';

  // Render font pairs
  const fg = $('#fontGrid');
  fg.innerHTML = mood.fonts.map((f, i) => `
    <div class="font-card ${i === 0 ? 'selected' : ''}" onclick="selectFont(${i})" data-idx="${i}">
      <div class="font-preview" style="font-family:'${f.heading}',serif">${f.heading}</div>
      <div class="font-body-preview" style="font-family:'${f.body}',sans-serif">${f.body}</div>
      <div class="font-meta">Heading · Body</div>
    </div>`
  ).join('');
  $('#fontSection').style.display = 'block';

  $('#step4Next').disabled = false;
}

function selectPalette(idx) {
  state.style.paletteIndex = idx;
  $$('.palette-card').forEach((c) => c.classList.toggle('selected', parseInt(c.dataset.idx) === idx));
}

function selectFont(idx) {
  state.style.fontIndex = idx;
  $$('.font-card').forEach((c) => c.classList.toggle('selected', parseInt(c.dataset.idx) === idx));
}

/* ── Step 5: Connect ─────────────────────────────────────────────────────────── */
function goStep5() {
  if (!state.style.mood) {
    showAlert('step4Alert', 'warning', '⚠️ Please choose a style first.');
    return;
  }
  clearAlert('step4Alert');
  renderCredForm();
  showStep(5);
}

function renderCredForm() {
  const p = PLATFORMS.find((p) => p.id === state.platform);
  const container = $('#credForm');
  $('#step5Subtitle').textContent = `Enter your ${p.name} credentials so we can build directly on your account.`;

  if (!p.needsCreds) {
    container.innerHTML = `
      <div class="no-creds-box">
        <div class="big-icon">📦</div>
        <h3>No account needed</h3>
        <p>We'll generate a complete HTML website and package it as a ZIP file. Host it on Netlify, GitHub Pages, or anywhere else — for free.</p>
      </div>`;
    $('#validateBtn').textContent = '✨ Generate & Download Website';
    return;
  }

  $('#validateBtn').textContent = '✅ Validate & Build Website';

  if (state.platform === 'shopify') {
    // Check for existing OAuth token
    fetch('/api/oauth/status').then(r => r.json()).then(status => {
      const shopify = status.shopify;
      if (shopify.connected) {
        document.getElementById('oauthShopifyStatus').innerHTML =
          `<div class="oauth-connected">✓ Connected as <strong>${shopify.shop}</strong>
           <button class="btn-clear" onclick="disconnectOAuth('shopify')" style="margin-left:10px">Disconnect</button></div>`;
        document.getElementById('validateBtn').textContent = '✅ Build Website';
      }
    }).catch(() => {});

    container.innerHTML = `
      <div id="oauthShopifyStatus"></div>
      <div class="oauth-divider"><span>Login with OAuth (recommended)</span></div>
      <div class="oauth-login-row">
        <div class="field-row" style="flex:1">
          <label>Your store domain</label>
          <input type="text" id="oauth_shop_input" placeholder="your-store.myshopify.com" autocomplete="off" />
        </div>
        <button class="btn-oauth shopify" onclick="loginWithShopify()">
          🛍️ Login with Shopify
        </button>
      </div>
      <div class="oauth-divider"><span>Or enter token manually</span></div>
      <div class="cred-group">
        <div class="field-row">
          <label>Store Domain</label>
          <input type="text" id="cred_shop_domain" placeholder="your-store.myshopify.com" autocomplete="off" />
        </div>
        <div class="field-row">
          <label>Admin API Access Token</label>
          <input type="password" id="cred_access_token" placeholder="shpat_xxxxxxxxxxxxxxxxxxxxxxxx" autocomplete="off" />
        </div>
      </div>
      <div class="cred-help" style="margin-top:16px">
        <strong>OAuth login</strong> requires a Shopify Partner app — <a href="/settings#oauth" target="_blank">configure in Settings →</a><br><br>
        <strong>Manual token:</strong> Shopify Admin → Settings → Apps → Develop apps → Create app → enable <code>write_pages, write_products, write_content</code> → Install → copy token.
        <a href="https://help.shopify.com/en/manual/apps/app-types/custom-apps" target="_blank" style="display:inline-block;margin-top:6px">Full guide →</a>
      </div>`;
  } else if (state.platform === 'webflow') {
    fetch('/api/oauth/status').then(r => r.json()).then(status => {
      const wf = status.webflow;
      if (wf.connected) {
        document.getElementById('oauthWebflowStatus').innerHTML =
          `<div class="oauth-connected">✓ Webflow account connected
           <button class="btn-clear" onclick="disconnectOAuth('webflow')" style="margin-left:10px">Disconnect</button></div>`;
        document.getElementById('validateBtn').textContent = '✅ Build Website';
      }
    }).catch(() => {});

    container.innerHTML = `
      <div id="oauthWebflowStatus"></div>
      <div class="oauth-login-row" style="margin-bottom:16px">
        <button class="btn-oauth webflow" onclick="loginWithWebflow()">
          ⚡ Login with Webflow
        </button>
        <span style="font-size:12px;color:var(--text-muted)">Requires OAuth app in <a href="/settings#oauth" target="_blank">Settings</a></span>
      </div>
      <div class="oauth-divider"><span>Or enter token manually</span></div>
      <div class="cred-group">
        <div class="field-row">
          <label>API Token</label>
          <input type="password" id="cred_api_token" placeholder="Webflow API token" autocomplete="off" />
        </div>
        <div class="field-row" id="siteSelectRow">
          <label>Site (auto-loaded after token entry)</label>
          <select class="site-select" id="cred_site_id">
            <option value="">— Enter token above then click Load Sites —</option>
          </select>
        </div>
        <button class="btn btn-secondary" style="width:fit-content" onclick="loadWebflowSites()">
          🔄 Load My Sites
        </button>
      </div>
      <div class="cred-help" style="margin-top:16px">
        <strong>Manual token:</strong> webflow.com → avatar → Account Settings → Integrations → API Access → Generate token.
        <a href="https://developers.webflow.com/reference/getting-started-with-v2" target="_blank" style="display:inline-block;margin-top:6px">Webflow API docs →</a>
      </div>`;
  } else if (state.platform === 'wix' || state.platform === 'wix_ecommerce') {
    container.innerHTML = `
      <div class="cred-group">
        <div class="field-row">
          <label>API Key</label>
          <input type="password" id="cred_api_key" placeholder="Wix API key" autocomplete="off" />
        </div>
        <div class="field-row">
          <label>Site ID</label>
          <input type="text" id="cred_site_id" placeholder="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx" autocomplete="off" />
        </div>
      </div>
      <div class="cred-help" style="margin-top:16px">
        <strong>How to get your Wix API key and Site ID:</strong>
        <ol>
          <li>Go to <a href="https://dev.wix.com" target="_blank">dev.wix.com</a> → sign in</li>
          <li>Click <strong>API Keys</strong> → <strong>Generate API Key</strong></li>
          <li>Set permissions: <strong>All Site Permissions</strong></li>
          <li>Find your Site ID in <strong>Dashboard URL</strong> after <code>/dashboard/</code></li>
        </ol>
        <a href="https://support.wix.com/en/article/getting-started-with-api-keys" target="_blank">Wix API guide →</a>
      </div>`;
  }
}

async function loadWebflowSites() {
  const token = $('#cred_api_token')?.value?.trim();
  if (!token) { showAlert('step5Alert', 'warning', '⚠️ Enter your API token first.'); return; }
  const select = $('#cred_site_id');
  select.innerHTML = "<option value=''>Loading…</option>";
  try {
    const res = await fetch('/api/webflow/sites', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ token }),
    });
    const data = await res.json();
    if (data.sites && data.sites.length) {
      select.innerHTML = data.sites.map((s) => `<option value="${s.id}">${s.name}</option>`).join('');
      clearAlert('step5Alert');
    } else {
      select.innerHTML = "<option value=''>No sites found — create one in Webflow first</option>";
    }
  } catch {
    select.innerHTML = "<option value=''>Error loading sites</option>";
  }
}

function collectCredentials() {
  const creds = {};
  if (state.platform === 'shopify') {
    creds.shop_domain = $('#cred_shop_domain')?.value?.trim() || '';
    creds.access_token = $('#cred_access_token')?.value?.trim() || '';
  } else if (state.platform === 'webflow') {
    creds.api_token = $('#cred_api_token')?.value?.trim() || '';
    creds.site_id = $('#cred_site_id')?.value?.trim() || '';
  } else if (state.platform === 'wix' || state.platform === 'wix_ecommerce') {
    creds.api_key = $('#cred_api_key')?.value?.trim() || '';
    creds.site_id = $('#cred_site_id')?.value?.trim() || '';
  }
  return creds;
}

async function validateAndBuild() {
  const p = PLATFORMS.find((p) => p.id === state.platform);
  clearAlert('step5Alert');

  if (!p.needsCreds) {
    state.credentials = {};
    showStep(6);
    runBuild();
    return;
  }

  const creds = collectCredentials();
  const btn = $('#validateBtn');
  setLoading(btn, true, 'Validating…');

  try {
    const res = await fetch('/api/validate', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ platform: state.platform, credentials: creds }),
    });
    const data = await res.json();
    if (!data.ok) {
      showAlert('step5Alert', 'error', `❌ ${data.message}`);
      setLoading(btn, false, '✅ Validate & Build Website');
      return;
    }
    showAlert('step5Alert', 'success', `✅ ${data.message}`);
    state.credentials = creds;
    setTimeout(() => { showStep(6); runBuild(); }, 900);
  } catch {
    showAlert('step5Alert', 'error', 'Network error. Please try again.');
    setLoading(btn, false, '✅ Validate & Build Website');
  }
}

/* ── Step 6: Build ─────────────────────────────────────────────────────────── */
async function runBuild() {
  $('#buildingState').style.display = 'block';
  $('#resultState').style.display = 'none';
  animateProgress();

  // Gather style data to send
  const mood = MOODS.find((m) => m.id === state.style.mood);
  const palette = mood ? mood.palettes[state.style.paletteIndex] : null;
  const font = mood ? mood.fonts[state.style.fontIndex] : null;

  const stylePayload = mood ? {
    mood: mood.id,
    mood_name: mood.name,
    primary_color: palette?.colors[0] || null,
    accent_color: palette?.colors[1] || null,
    bg_color: palette?.colors[2] || null,
    text_color: palette?.colors[3] || null,
    heading_font: font?.heading || null,
    body_font: font?.body || null,
  } : null;

  try {
    const res = await fetch('/api/create', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        description: state.description,
        platform: state.platform,
        credentials: state.credentials,
        style: stylePayload,
        logo: state.logoDataUrl,
        website_type: state.websiteType,
      }),
    });
    const data = await res.json();
    if (data.error) { showBuildError(data.error); return; }
    state.result = data;
    state.buildId = data.build_id || null;
    showBuildResult(data);
  } catch (err) {
    showBuildError('Network error: ' + err.message);
  }
}

function animateProgress() {
  const steps = ['bp1', 'bp2', 'bp3', 'bp4', 'bp5'];
  const delays = [0, 900, 1800, 2900, 4000];
  steps.forEach((id, i) => {
    setTimeout(() => {
      $$('.build-step').forEach((el) => el.classList.remove('active'));
      const el = $(`#${id}`);
      if (el) el.classList.add('active');
      if (i > 0) $(`#${steps[i - 1]}`)?.classList.add('done');
    }, delays[i]);
  });
}

function showBuildResult(data) {
  $$('.build-step').forEach((el) => { el.classList.remove('active'); el.classList.add('done'); });

  setTimeout(() => {
    $('#buildingState').style.display = 'none';
    $('#resultState').style.display = 'block';

    const p = PLATFORMS.find((p) => p.id === state.platform);
    const businessName = data.content?.business_name || 'Your Business';

    $('#resultIcon').textContent = data.success ? p.emoji : '⚠️';
    $('#resultTitle').textContent = data.success ? `${businessName} is ready!` : 'Partially completed';
    $('#resultNote').textContent = data.note || '';

    if (state.platform === 'framer') {
      $('#downloadBox').style.display = 'block';
      $('#resultUrl').style.display = 'none';
      if (data.preview_url) {
        $('#previewBtn').style.display = 'inline-flex';
        $('#previewBtn').dataset.url = data.preview_url;
      }
    } else if (data.url) {
      $('#resultUrl').style.display = 'flex';
      $('#urlLink').href = data.url;
      $('#urlLink').textContent = data.url;
      $('#downloadBox').style.display = 'none';
    }

    if (data.admin_url && state.platform !== 'framer') {
      $('#adminBox').style.display = 'flex';
      $('#adminLink').href = data.admin_url;
      $('#adminLink').textContent = data.admin_url;
    }

    const created = data.created || [];
    if (created.length) {
      $('#createdList').innerHTML = `
        <div style="font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:0.5px;color:var(--text-muted);margin-bottom:8px">What was created</div>
        <div class="created-list">${created.map((c) => `<div class="created-item">${escHtml(c)}</div>`).join('')}</div>`;
    }

    const errors = data.errors || [];
    if (errors.length) {
      $('#errorList').innerHTML = `
        <div style="font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:0.5px;color:#fca5a5;margin:16px 0 8px">Warnings</div>
        ${errors.map((e) => `<div class="error-item">${escHtml(e)}</div>`).join('')}`;
    }

    // SEO Checklist
    renderSeoChecklist(data);
  }, 500);
}

function renderSeoChecklist(data) {
  const checklist = [...SEO_ITEMS];
  // Mark meta description as done if content has one
  if (data.content?.meta_description) checklist[0].done = true;

  $('#seoItems').innerHTML = checklist.map((item) => `
    <div class="seo-item ${item.done ? 'done' : ''}">
      <span class="seo-check">${item.done ? '✓' : '○'}</span>
      <span class="seo-text">${item.text}</span>
      ${item.link ? `<a href="${item.link}" target="_blank" class="seo-link">Do this →</a>` : ''}
    </div>`
  ).join('');

  $('#seoChecklist').style.display = 'block';
}

function openPreview() {
  const url = $('#previewBtn').dataset.url;
  if (url) window.open(url, '_blank');
}

function showBuildError(msg) {
  $$('.build-step').forEach((el) => el.classList.remove('active'));
  $('#buildingState').style.display = 'none';
  $('#resultState').style.display = 'block';
  $('#resultIcon').textContent = '❌';
  $('#resultTitle').textContent = 'Something went wrong';
  $('#resultNote').textContent = msg;
  $('#resultUrl').style.display = 'none';
  $('#downloadBox').style.display = 'none';
  $('#adminBox').style.display = 'none';
  $('#seoChecklist').style.display = 'none';
}

/* ── ZIP download ───────────────────────────────────────────────────────────── */
async function downloadZip() {
  const btn = $('#downloadZipBtn');
  setLoading(btn, true, 'Preparing…');
  const mood = MOODS.find((m) => m.id === state.style.mood);
  const palette = mood ? mood.palettes[state.style.paletteIndex] : null;
  const font = mood ? mood.fonts[state.style.fontIndex] : null;
  try {
    const res = await fetch('/api/download-zip', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        description: state.description,
        platform: state.platform,
        credentials: {},
        style: mood ? {
          mood: mood.id,
          primary_color: palette?.colors[0],
          accent_color: palette?.colors[1],
          heading_font: font?.heading,
          body_font: font?.body,
        } : null,
        logo: state.logoDataUrl,
      }),
    });
    if (!res.ok) { alert('Download failed.'); return; }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = 'website.zip'; a.click();
    URL.revokeObjectURL(url);
  } catch (err) {
    alert('Download error: ' + err.message);
  } finally {
    setLoading(btn, false, '⬇ Download Website (.zip)');
  }
}

/* ── Start over ─────────────────────────────────────────────────────────────── */
function buildAnother() {
  state.websiteType = null;
  state.platform = null;
  state.credentials = {};
  state.result = null;
  state.buildId = null;
  state.style = { mood: null, paletteIndex: 0, fontIndex: 0 };
  state.logoDataUrl = null;
  state.description = '';
  $('#descInput').value = '';
  updateCharCount();
  removeLogo();
  renderTypeGrid();
  showStep(1);
}

/* ── Helpers ─────────────────────────────────────────────────────────────────── */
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
function setLoading(btn, loading, label) {
  btn.disabled = loading;
  btn.innerHTML = loading ? `<span class="spinner"></span> ${label}` : label;
}
function escHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

/* ── OAuth helpers ───────────────────────────────────────────────────────────── */
function loginWithShopify() {
  const shopInput = $('#oauth_shop_input')?.value?.trim() || $('#cred_shop_domain')?.value?.trim();
  if (!shopInput) {
    showAlert('step5Alert', 'warning', '⚠️ Enter your store domain first (e.g. my-store.myshopify.com).');
    return;
  }
  window.location.href = `/oauth/init/shopify?shop=${encodeURIComponent(shopInput)}`;
}

function loginWithWebflow() {
  window.location.href = '/oauth/init/webflow';
}

async function disconnectOAuth(platform) {
  await fetch('/api/oauth/disconnect', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ platform }),
  });
  renderCredForm(); // re-render to show disconnected state
}

/* ── Handle OAuth return ─────────────────────────────────────────────────────── */
function _checkOAuthReturn() {
  const params = new URLSearchParams(window.location.search);
  const ok     = params.get('oauth_success');
  const fail   = params.get('oauth_error');

  if (ok || fail) {
    // Clean the URL
    window.history.replaceState({}, '', '/creator');
  }

  if (ok === 'shopify' || ok === 'webflow') {
    // Jump straight to the connect step with the platform pre-selected
    state.websiteType = state.websiteType || 'other';
    state.platform    = ok;
    state.style.mood  = state.style.mood || 'minimal';
    renderCredForm();
    showStep(5);
    showAlert('step5Alert', 'success',
      `✅ ${ok.charAt(0).toUpperCase() + ok.slice(1)} connected! Click Build to continue.`);
  }

  if (fail) {
    showAlert('step5Alert', 'error',
      `❌ OAuth login for ${fail} failed. Check your Client ID and Secret in Settings.`);
  }
}

/* ── Init ─────────────────────────────────────────────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
  renderTypeGrid();
  $('#descInput').addEventListener('input', updateCharCount);

  // Allow pressing Enter in the place search input
  $('#placeSearch').addEventListener('keydown', (e) => {
    if (e.key === 'Enter') searchPlace();
  });

  _checkOAuthReturn();
  showStep(1);
});
