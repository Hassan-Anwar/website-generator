/* ════════════════════════════════════════
   Website Creator — Frontend Logic
   ════════════════════════════════════════ */

const EXAMPLES = [
  "My business is called 'Brew & Co', a specialty coffee shop in Manchester. We serve single-origin espresso drinks, handmade pastries, and offer a quiet work-from-café membership. Our vibe is warm, independent, and community-focused.",
  "My business is called 'Lumière', a luxury hair salon in London's Notting Hill. We specialise in balayage, colour correction, and precision cuts. Our target clients are women aged 25–45 who value quality over price.",
  "I run an online clothing brand called 'Sonder Studio'. We sell minimalist, sustainable everyday wear for women — basics done beautifully. Our collections include tops, trousers, knitwear, and outerwear in neutral palettes.",
  "My gym is called 'APEX', a boutique fitness studio in Birmingham. We offer CrossFit classes, personal training, and nutrition coaching. We're focused on serious athletes who want results, not just a casual gym experience.",
  "I'm a solicitor running my own practice called 'Anwar Legal'. I specialise in employment law and personal injury claims. My clients are individuals, not businesses. I offer free initial consultations.",
];

const PLATFORMS = [
  {
    id: "shopify",
    emoji: "🛍️",
    name: "Shopify",
    desc: "Creates pages, products & collections on your store.",
    capability: "Goes live on your store",
    capClass: "cap-live",
    needsCreds: true,
  },
  {
    id: "wix_ecommerce",
    emoji: "🏪",
    name: "Wix eCommerce",
    desc: "Creates pages and product catalogue on your Wix site.",
    capability: "Goes live on Wix",
    capClass: "cap-live",
    needsCreds: true,
  },
  {
    id: "wix",
    emoji: "🌐",
    name: "Wix",
    desc: "Creates and structures pages on your existing Wix site.",
    capability: "Goes live on Wix",
    capClass: "cap-live",
    needsCreds: true,
  },
  {
    id: "webflow",
    emoji: "⚡",
    name: "Webflow",
    desc: "Creates pages and CMS collections on your Webflow project.",
    capability: "Goes live on Webflow",
    capClass: "cap-live",
    needsCreds: true,
  },
  {
    id: "framer",
    emoji: "🎨",
    name: "Framer / HTML",
    desc: "Generates a complete 4-page website — download and host anywhere.",
    capability: "Download as ZIP",
    capClass: "cap-download",
    needsCreds: false,
  },
];

/* ── State ── */
const state = {
  step: 1,
  description: "",
  platform: null,
  credentials: {},
  result: null,
};

/* ── DOM helpers ── */
const $ = (s) => document.querySelector(s);
const $$ = (s) => document.querySelectorAll(s);

function showStep(n) {
  state.step = n;
  $$(".section").forEach((el) => el.classList.remove("active"));
  $(`#step${n}`).classList.add("active");
  $$(".step").forEach((el) => {
    const num = parseInt(el.dataset.step);
    el.classList.remove("active", "done");
    if (num === n) el.classList.add("active");
    if (num < n) el.classList.add("done");
  });
  $$(".step-line").forEach((el) => {
    el.classList.toggle("done", parseInt(el.dataset.after) < n);
  });
  window.scrollTo({ top: 0, behavior: "smooth" });
}

/* ── Step 1: Description ── */
function useExample(i) {
  const ta = $("#descInput");
  ta.value = EXAMPLES[i];
  updateCharCount();
  ta.focus();
}

function updateCharCount() {
  const len = $("#descInput").value.length;
  $("#charCount").textContent = len;
}

/* ── Step 2: Platform ── */
function renderPlatforms() {
  const grid = $("#platformGrid");
  grid.innerHTML = PLATFORMS.map(
    (p) => `
    <div class="platform-card ${state.platform === p.id ? "selected" : ""}"
         onclick="selectPlatform('${p.id}')" data-id="${p.id}">
      <div class="platform-logo">${p.emoji}</div>
      <div class="platform-name">${p.name}</div>
      <div class="platform-desc">${p.desc}</div>
      <span class="platform-capability ${p.capClass}">${p.capability}</span>
    </div>`
  ).join("");
}

function selectPlatform(id) {
  state.platform = id;
  $$(".platform-card").forEach((c) => {
    c.classList.toggle("selected", c.dataset.id === id);
  });
  $("#step2Next").disabled = false;
}

function goStep2() {
  const desc = $("#descInput").value.trim();
  if (desc.length < 15) {
    showAlert("step1Alert", "warning", "⚠️ Please write a bit more about your business (at least a sentence).");
    return;
  }
  clearAlert("step1Alert");
  state.description = desc;
  renderPlatforms();
  showStep(2);
}

function goStep3() {
  if (!state.platform) return;
  renderCredForm();
  showStep(3);
}

/* ── Step 3: Credentials ── */
function renderCredForm() {
  const p = PLATFORMS.find((p) => p.id === state.platform);
  const container = $("#credForm");
  $("#step3Subtitle").textContent = `Enter your ${p.name} credentials so we can build directly on your account.`;

  if (!p.needsCreds) {
    container.innerHTML = `
      <div class="no-creds-box">
        <div class="big-icon">📦</div>
        <h3>No account needed</h3>
        <p>We'll generate a complete HTML website and package it as a ZIP file ready to host anywhere — Netlify, GitHub Pages, your own server, or even just open locally.</p>
      </div>`;
    $("#validateBtn").textContent = "✨ Generate & Download Website";
    return;
  }

  $("#validateBtn").textContent = "✅ Validate & Build Website";

  if (state.platform === "shopify") {
    container.innerHTML = `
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
        <strong>How to get your Shopify Admin API token:</strong>
        <ol>
          <li>In Shopify Admin → <strong>Settings → Apps and sales channels</strong></li>
          <li>Click <strong>Develop apps</strong> → <strong>Create an app</strong></li>
          <li>Under <strong>Configuration</strong> → enable: <code>write_pages</code>, <code>write_products</code>, <code>write_content</code></li>
          <li>Install the app and copy the <strong>Admin API access token</strong></li>
        </ol>
        <a href="https://help.shopify.com/en/manual/apps/app-types/custom-apps" target="_blank">Full guide →</a>
      </div>`;
  } else if (state.platform === "webflow") {
    container.innerHTML = `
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
        <strong>How to get your Webflow API token:</strong>
        <ol>
          <li>Go to <strong>webflow.com</strong> → click your avatar → <strong>Account Settings</strong></li>
          <li>Click <strong>Integrations</strong> → scroll to <strong>API Access</strong></li>
          <li>Click <strong>Generate API token</strong> and copy it</li>
          <li>You must have an existing Webflow site — create one first if needed</li>
        </ol>
        <a href="https://developers.webflow.com/reference/getting-started-with-v2" target="_blank">Webflow API docs →</a>
      </div>`;
  } else if (state.platform === "wix" || state.platform === "wix_ecommerce") {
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
          <li>Copy the key — and find your Site ID in <strong>Dashboard URL</strong> after <code>/dashboard/</code></li>
        </ol>
        <a href="https://support.wix.com/en/article/getting-started-with-api-keys" target="_blank">Wix API guide →</a>
      </div>`;
  }
}

async function loadWebflowSites() {
  const token = $("#cred_api_token")?.value?.trim();
  if (!token) {
    showAlert("step3Alert", "warning", "⚠️ Enter your API token first.");
    return;
  }
  const select = $("#cred_site_id");
  select.innerHTML = "<option value=''>Loading…</option>";
  try {
    const res = await fetch("/api/webflow/sites", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ token }),
    });
    const data = await res.json();
    if (data.sites && data.sites.length) {
      select.innerHTML = data.sites
        .map((s) => `<option value="${s.id}">${s.name}</option>`)
        .join("");
      clearAlert("step3Alert");
    } else {
      select.innerHTML = "<option value=''>No sites found — create one in Webflow first</option>";
    }
  } catch {
    select.innerHTML = "<option value=''>Error loading sites</option>";
  }
}

function collectCredentials() {
  const creds = {};
  if (state.platform === "shopify") {
    creds.shop_domain = $("#cred_shop_domain")?.value?.trim() || "";
    creds.access_token = $("#cred_access_token")?.value?.trim() || "";
  } else if (state.platform === "webflow") {
    creds.api_token = $("#cred_api_token")?.value?.trim() || "";
    creds.site_id = $("#cred_site_id")?.value?.trim() || "";
  } else if (state.platform === "wix" || state.platform === "wix_ecommerce") {
    creds.api_key = $("#cred_api_key")?.value?.trim() || "";
    creds.site_id = $("#cred_site_id")?.value?.trim() || "";
  }
  return creds;
}

async function validateAndBuild() {
  const p = PLATFORMS.find((p) => p.id === state.platform);
  clearAlert("step3Alert");

  // Framer / HTML — skip validation, go straight to build
  if (!p.needsCreds) {
    state.credentials = {};
    showStep(4);
    runBuild();
    return;
  }

  const creds = collectCredentials();
  const btn = $("#validateBtn");
  setLoading(btn, true, "Validating…");

  try {
    const res = await fetch("/api/validate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ platform: state.platform, credentials: creds }),
    });
    const data = await res.json();

    if (!data.ok) {
      showAlert("step3Alert", "error", `❌ ${data.message}`);
      setLoading(btn, false, "✅ Validate & Build Website");
      return;
    }

    showAlert("step3Alert", "success", `✅ ${data.message}`);
    state.credentials = creds;

    // Short pause so user sees the success message, then build
    setTimeout(() => {
      showStep(4);
      runBuild();
    }, 900);
  } catch (err) {
    showAlert("step3Alert", "error", "Network error. Please try again.");
    setLoading(btn, false, "✅ Validate & Build Website");
  }
}

/* ── Step 4: Build ── */
async function runBuild() {
  const p = PLATFORMS.find((p) => p.id === state.platform);

  // Show building state
  $("#buildingState").style.display = "block";
  $("#resultState").style.display = "none";

  // Animate progress steps
  animateProgress();

  try {
    const res = await fetch("/api/create", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        description: state.description,
        platform: state.platform,
        credentials: state.credentials,
      }),
    });
    const data = await res.json();

    if (data.error) {
      showBuildError(data.error);
      return;
    }

    state.result = data;
    showBuildResult(data);
  } catch (err) {
    showBuildError("Network error: " + err.message);
  }
}

function animateProgress() {
  const steps = ["bp1", "bp2", "bp3", "bp4"];
  const delays = [0, 1200, 2400, 3800];
  steps.forEach((id, i) => {
    setTimeout(() => {
      $$(".build-step").forEach((el) => el.classList.remove("active"));
      const el = $(`#${id}`);
      if (el) el.classList.add("active");
      // Mark previous as done
      if (i > 0) $(`#${steps[i - 1]}`)?.classList.add("done");
    }, delays[i]);
  });
}

function showBuildResult(data) {
  // Mark all build steps done
  $$(".build-step").forEach((el) => { el.classList.remove("active"); el.classList.add("done"); });

  setTimeout(() => {
    $("#buildingState").style.display = "none";
    $("#resultState").style.display = "block";

    const p = PLATFORMS.find((p) => p.id === state.platform);
    const businessName = data.content?.business_name || "Your Business";

    $("#resultIcon").textContent = data.success ? p.emoji : "⚠️";
    $("#resultTitle").textContent = data.success
      ? `${businessName} is ready!`
      : "Partially completed";
    $("#resultNote").textContent = data.note || "";

    // URL or download
    if (state.platform === "framer") {
      $("#downloadBox").style.display = "block";
      $("#resultUrl").style.display = "none";
    } else if (data.url) {
      $("#resultUrl").style.display = "flex";
      const link = $("#urlLink");
      link.href = data.url;
      link.textContent = data.url;
      $("#downloadBox").style.display = "none";
    }

    // Admin link
    if (data.admin_url && state.platform !== "framer") {
      $("#adminBox").style.display = "flex";
      const al = $("#adminLink");
      al.href = data.admin_url;
      al.textContent = data.admin_url;
    }

    // Created list
    const created = data.created || [];
    const createdHtml = created.map((c) => `<div class="created-item">${escHtml(c)}</div>`).join("");
    if (createdHtml) {
      $("#createdList").innerHTML = `
        <div style="font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:0.5px;color:var(--text-muted);margin-bottom:8px">What was created</div>
        <div class="created-list">${createdHtml}</div>`;
    }

    // Errors
    const errors = data.errors || [];
    const errHtml = errors.map((e) => `<div class="error-item">${escHtml(e)}</div>`).join("");
    if (errHtml) {
      $("#errorList").innerHTML = `
        <div style="font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:0.5px;color:#fca5a5;margin:16px 0 8px">Warnings</div>
        ${errHtml}`;
    }
  }, 500);
}

function showBuildError(msg) {
  $$(".build-step").forEach((el) => el.classList.remove("active"));
  $("#buildingState").style.display = "none";
  $("#resultState").style.display = "block";
  $("#resultIcon").textContent = "❌";
  $("#resultTitle").textContent = "Something went wrong";
  $("#resultNote").textContent = msg;
  $("#resultUrl").style.display = "none";
  $("#downloadBox").style.display = "none";
  $("#adminBox").style.display = "none";
}

/* ── ZIP download ── */
async function downloadZip() {
  const btn = $("#downloadZipBtn");
  setLoading(btn, true, "Preparing…");
  try {
    const res = await fetch("/api/download-zip", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        description: state.description,
        platform: state.platform,
        credentials: {},
      }),
    });
    if (!res.ok) { alert("Download failed."); return; }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "website.zip";
    a.click();
    URL.revokeObjectURL(url);
  } catch (err) {
    alert("Download error: " + err.message);
  } finally {
    setLoading(btn, false, "⬇ Download Website (.zip)");
  }
}

/* ── Start over ── */
function buildAnother() {
  state.platform = null;
  state.credentials = {};
  state.result = null;
  $("#descInput").value = "";
  updateCharCount();
  showStep(1);
}

/* ── Helpers ── */
function showAlert(id, type, html) {
  const el = $(`#${id}`);
  if (!el) return;
  el.className = `alert alert-${type}`;
  el.innerHTML = html;
  el.style.display = "flex";
}
function clearAlert(id) {
  const el = $(`#${id}`);
  if (el) el.style.display = "none";
}
function setLoading(btn, loading, label) {
  btn.disabled = loading;
  btn.innerHTML = loading ? `<span class="spinner"></span> ${label}` : label;
}
function escHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

/* ── Init ── */
document.addEventListener("DOMContentLoaded", () => {
  $("#descInput").addEventListener("input", updateCharCount);
  showStep(1);
});
