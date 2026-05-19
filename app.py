import os
import json
import base64
import uuid
import secrets
import datetime
import urllib.request
import urllib.parse
import urllib.error
import socket

from flask import (Flask, render_template, request, jsonify,
                   send_file, redirect, url_for, session)
from dotenv import load_dotenv
import io

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", secrets.token_hex(32))
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

import settings_store
import notifications_store

BUILDS_FILE    = os.path.join(os.path.dirname(__file__), "builds.json")
PREVIEWS_DIR   = os.path.join(os.path.dirname(__file__), "previews")


def _api_key(name: str) -> str:
    env_map = {"google_places": "GOOGLE_PLACES_API_KEY", "anthropic": "ANTHROPIC_API_KEY"}
    saved = settings_store.get(f"api_keys.{name}", "")
    if saved:
        return saved
    env_var = env_map.get(name, "")
    return os.getenv(env_var, "") if env_var else ""


# ── Builds history ──────────────────────────────────────────────────────────

def _load_builds() -> list:
    if not os.path.exists(BUILDS_FILE):
        return []
    try:
        with open(BUILDS_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def _save_build(record: dict):
    builds = _load_builds()
    builds.insert(0, record)
    with open(BUILDS_FILE, "w", encoding="utf-8") as f:
        json.dump(builds[:100], f, indent=2)


# ── Pages ───────────────────────────────────────────────────────────────────

@app.route("/")
def home():
    return render_template("home.html",
                           unread=notifications_store.unread_count())


@app.route("/creator")
def creator():
    settings   = settings_store.load()
    oauth_ok   = request.args.get("oauth_success", "")
    oauth_fail = request.args.get("oauth_error",   "")
    if oauth_ok:
        notifications_store.add("oauth_success", f"{oauth_ok.title()} connected",
                                f"Your {oauth_ok.title()} account was linked successfully.", "/creator")
    if oauth_fail:
        notifications_store.add("oauth_error", "Connection failed",
                                f"OAuth for {oauth_fail} failed. Check your client credentials in Settings.", "/settings")
    return render_template(
        "index.html",
        default_platform  = settings["preferences"].get("default_platform", "framer"),
        default_business  = settings["preferences"].get("default_business_name", ""),
        oauth_tokens      = settings.get("oauth_tokens", {}),
        unread            = notifications_store.unread_count(),
    )


@app.route("/settings")
def settings_page():
    settings = settings_store.load()
    return render_template("settings.html", settings=settings,
                           unread=notifications_store.unread_count())


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html", builds=_load_builds(),
                           unread=notifications_store.unread_count())


@app.route("/domains")
def domains():
    return render_template("domains.html",
                           unread=notifications_store.unread_count())


@app.route("/notifications")
def notifications_page():
    items = notifications_store.load()
    notifications_store.mark_all_read()
    return render_template("notifications.html", notifications=items,
                           unread=0)


# ── Settings API ────────────────────────────────────────────────────────────

@app.route("/api/settings", methods=["GET"])
def get_settings():
    s = settings_store.load()
    masked = json.loads(json.dumps(s))
    for k, v in masked["api_keys"].items():
        if v:
            masked["api_keys"][k] = "•" * min(len(v), 8) + v[-4:] if len(v) > 4 else "••••"
    for k, v in masked.get("oauth", {}).items():
        if v and "secret" in k:
            masked["oauth"][k] = "•" * 8
    return jsonify(masked)


@app.route("/api/settings", methods=["POST"])
def save_settings():
    data    = request.get_json()
    current = settings_store.load()
    if "api_keys" in data:
        for k, v in data["api_keys"].items():
            if v and "•" not in v:
                current["api_keys"][k] = v.strip()
            elif not v:
                current["api_keys"][k] = ""
    if "oauth" in data:
        for k, v in data["oauth"].items():
            if v and "•" not in v:
                current["oauth"][k] = v.strip()
            elif not v:
                current["oauth"][k] = ""
    if "preferences" in data:
        current["preferences"].update(data["preferences"])
    settings_store.save(current)
    return jsonify({"ok": True, "message": "Settings saved."})


@app.route("/api/settings/clear-key", methods=["POST"])
def clear_key():
    data = request.get_json()
    key  = data.get("key", "")
    current = settings_store.load()
    for section in ("api_keys", "oauth", "oauth_tokens"):
        if key in current.get(section, {}):
            current[section][key] = ""
    settings_store.save(current)
    return jsonify({"ok": True})


@app.route("/api/settings/test", methods=["POST"])
def test_connection():
    data     = request.get_json()
    platform = data.get("platform", "")
    try:
        if platform == "google_places":
            key = _api_key("google_places")
            if not key:
                return jsonify({"ok": False, "message": "No Google Places key saved."})
            result = _fetch(f"https://maps.googleapis.com/maps/api/place/textsearch/json?query=test&key={key}")
            ok = result.get("status") in ("OK", "ZERO_RESULTS")
            return jsonify({"ok": ok, "message": "Connected to Google Places API." if ok else result.get("status", "Failed")})

        if platform == "anthropic":
            key = _api_key("anthropic")
            if not key:
                return jsonify({"ok": False, "message": "No Anthropic key saved."})
            req = urllib.request.Request(
                "https://api.anthropic.com/v1/models",
                headers={"x-api-key": key, "anthropic-version": "2023-06-01"},
            )
            try:
                with urllib.request.urlopen(req, timeout=8):
                    return jsonify({"ok": True, "message": "Anthropic API key is valid."})
            except urllib.error.HTTPError as e:
                return jsonify({"ok": False, "message": f"Anthropic error: HTTP {e.code}"})

        if platform == "shopify":
            from publishers.shopify import ShopifyPublisher
            domain = settings_store.get("api_keys.shopify_domain", "") or settings_store.get("oauth_tokens.shopify_shop", "")
            token  = settings_store.get("api_keys.shopify_token", "")  or settings_store.get("oauth_tokens.shopify_token", "")
            if not domain or not token:
                return jsonify({"ok": False, "message": "Store domain and token required."})
            pub = ShopifyPublisher(domain, token)
            ok, msg = pub.validate()
            return jsonify({"ok": ok, "message": msg})

        if platform == "webflow":
            from publishers.webflow import WebflowPublisher
            token = settings_store.get("api_keys.webflow_token", "") or settings_store.get("oauth_tokens.webflow_token", "")
            if not token:
                return jsonify({"ok": False, "message": "No Webflow token saved."})
            pub = WebflowPublisher(token)
            ok, msg = pub.validate()
            return jsonify({"ok": ok, "message": msg})

        if platform == "wix":
            from publishers.wix import WixPublisher
            key     = settings_store.get("api_keys.wix_api_key", "")
            site_id = settings_store.get("api_keys.wix_site_id", "")
            if not key:
                return jsonify({"ok": False, "message": "No Wix API key saved."})
            pub = WixPublisher(key, site_id or None)
            ok, msg = pub.validate()
            return jsonify({"ok": ok, "message": msg})

        return jsonify({"ok": False, "message": f"Unknown platform: {platform}"})
    except Exception as e:
        return jsonify({"ok": False, "message": str(e)})


# ── OAuth ───────────────────────────────────────────────────────────────────

@app.route("/oauth/init/shopify")
def shopify_oauth_init():
    shop = request.args.get("shop", "").strip().lower()
    if not shop:
        return "Missing shop parameter.", 400
    if not shop.endswith(".myshopify.com"):
        shop = shop + ".myshopify.com"

    client_id = settings_store.get("oauth.shopify_client_id", "")
    if not client_id:
        return redirect("/settings?msg=shopify_oauth_missing")

    state = secrets.token_hex(16)
    session["oauth_state"]       = state
    session["oauth_shop_domain"] = shop

    redirect_uri = url_for("shopify_oauth_callback", _external=True)
    scopes       = "write_pages,write_products,write_content,read_themes"
    auth_url = (
        f"https://{shop}/admin/oauth/authorize"
        f"?client_id={urllib.parse.quote(client_id)}"
        f"&scope={scopes}"
        f"&redirect_uri={urllib.parse.quote(redirect_uri, safe='')}"
        f"&state={state}"
    )
    return redirect(auth_url)


@app.route("/oauth/callback/shopify")
def shopify_oauth_callback():
    code  = request.args.get("code", "")
    shop  = request.args.get("shop", "")
    state = request.args.get("state", "")

    if state != session.get("oauth_state"):
        return redirect("/creator?oauth_error=shopify")

    client_id     = settings_store.get("oauth.shopify_client_id", "")
    client_secret = settings_store.get("oauth.shopify_client_secret", "")

    payload = json.dumps({
        "client_id": client_id,
        "client_secret": client_secret,
        "code": code,
    }).encode()
    token_req = urllib.request.Request(
        f"https://{shop}/admin/oauth/access_token",
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(token_req, timeout=10) as r:
            token_data = json.loads(r.read().decode())
        access_token = token_data.get("access_token", "")
    except Exception:
        return redirect("/creator?oauth_error=shopify")

    current = settings_store.load()
    current["oauth_tokens"]["shopify_shop"]  = shop
    current["oauth_tokens"]["shopify_token"] = access_token
    # Also sync into api_keys so existing publish logic picks it up
    current["api_keys"]["shopify_domain"] = shop
    current["api_keys"]["shopify_token"]  = access_token
    settings_store.save(current)

    session.pop("oauth_state", None)
    session.pop("oauth_shop_domain", None)
    return redirect("/creator?oauth_success=shopify")


@app.route("/oauth/init/webflow")
def webflow_oauth_init():
    client_id = settings_store.get("oauth.webflow_client_id", "")
    if not client_id:
        return redirect("/settings?msg=webflow_oauth_missing")

    state = secrets.token_hex(16)
    session["oauth_state"] = state

    redirect_uri = url_for("webflow_oauth_callback", _external=True)
    auth_url = (
        "https://webflow.com/oauth/authorize"
        f"?client_id={urllib.parse.quote(client_id)}"
        "&response_type=code"
        "&scope=sites%3Aread+pages%3Awrite+cms%3Awrite"
        f"&redirect_uri={urllib.parse.quote(redirect_uri, safe='')}"
        f"&state={state}"
    )
    return redirect(auth_url)


@app.route("/oauth/callback/webflow")
def webflow_oauth_callback():
    code  = request.args.get("code", "")
    state = request.args.get("state", "")

    if state != session.get("oauth_state"):
        return redirect("/creator?oauth_error=webflow")

    client_id     = settings_store.get("oauth.webflow_client_id", "")
    client_secret = settings_store.get("oauth.webflow_client_secret", "")
    redirect_uri  = url_for("webflow_oauth_callback", _external=True)

    payload = urllib.parse.urlencode({
        "client_id":     client_id,
        "client_secret": client_secret,
        "code":          code,
        "grant_type":    "authorization_code",
        "redirect_uri":  redirect_uri,
    }).encode()
    token_req = urllib.request.Request(
        "https://api.webflow.com/oauth/access_token",
        data=payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    try:
        with urllib.request.urlopen(token_req, timeout=10) as r:
            token_data = json.loads(r.read().decode())
        access_token = token_data.get("access_token", "")
    except Exception:
        return redirect("/creator?oauth_error=webflow")

    current = settings_store.load()
    current["oauth_tokens"]["webflow_token"] = access_token
    current["api_keys"]["webflow_token"]     = access_token
    settings_store.save(current)

    session.pop("oauth_state", None)
    return redirect("/creator?oauth_success=webflow")


@app.route("/api/oauth/status")
def oauth_status():
    s = settings_store.load()
    t = s.get("oauth_tokens", {})
    return jsonify({
        "shopify": {
            "connected": bool(t.get("shopify_token")),
            "shop":      t.get("shopify_shop", ""),
        },
        "webflow": {
            "connected": bool(t.get("webflow_token")),
        },
    })


@app.route("/api/oauth/disconnect", methods=["POST"])
def oauth_disconnect():
    platform = request.get_json().get("platform", "")
    current  = settings_store.load()
    if platform == "shopify":
        current["oauth_tokens"]["shopify_token"] = ""
        current["oauth_tokens"]["shopify_shop"]  = ""
    elif platform == "webflow":
        current["oauth_tokens"]["webflow_token"] = ""
    settings_store.save(current)
    return jsonify({"ok": True})


# ── Notifications API ───────────────────────────────────────────────────────

@app.route("/api/notifications")
def get_notifications():
    return jsonify(notifications_store.load())


@app.route("/api/notifications/count")
def get_notification_count():
    return jsonify({"unread": notifications_store.unread_count()})


@app.route("/api/notifications/read", methods=["POST"])
def read_notification():
    notif_id = request.get_json().get("id", "")
    if notif_id == "all":
        notifications_store.mark_all_read()
    else:
        notifications_store.mark_read(notif_id)
    return jsonify({"ok": True})


@app.route("/api/notifications/<notif_id>", methods=["DELETE"])
def delete_notification(notif_id):
    notifications_store.delete(notif_id)
    return jsonify({"ok": True})


# ── Domain search ───────────────────────────────────────────────────────────

@app.route("/api/domains/check", methods=["POST"])
def check_domains():
    data = request.get_json()
    name = data.get("name", "").strip().lower()
    name = "".join(c for c in name if c.isalnum() or c == "-")
    if not name:
        return jsonify({"error": "No name provided"}), 400

    tlds = [".com", ".co.uk", ".io", ".co", ".net", ".org", ".app", ".store"]
    results = []
    for tld in tlds:
        domain    = name + tld
        status    = _check_domain(domain)
        results.append({
            "domain":    domain,
            "available": status,
            "buy_links": _registrar_links(domain),
        })
    return jsonify({"results": results, "searched": name})


def _check_domain(domain: str):
    """
    Returns True (likely available), False (taken), or None (unknown).
    Uses RDAP bootstrap for a quick, keyless lookup.
    """
    rdap_url = f"https://rdap.org/domain/{urllib.parse.quote(domain)}"
    try:
        req = urllib.request.Request(rdap_url, headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            # 200 means domain record found → registered → not available
            return False
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return True   # no RDAP record → likely available
        return None       # other HTTP error → unknown
    except Exception:
        # Fallback: try DNS
        try:
            socket.getaddrinfo(domain, None)
            return False  # resolves → taken
        except socket.gaierror:
            return True   # doesn't resolve → likely available


def _registrar_links(domain: str) -> list:
    enc = urllib.parse.quote(domain)
    return [
        {"name": "Namecheap",  "url": f"https://www.namecheap.com/domains/registration/results/?domain={enc}"},
        {"name": "GoDaddy",    "url": f"https://www.godaddy.com/domainsearch/find?domainToCheck={enc}"},
        {"name": "Cloudflare", "url": f"https://www.cloudflare.com/products/registrar/"},
        {"name": "Porkbun",    "url": f"https://porkbun.com/checkout/search?q={enc}"},
    ]


# ── Google Places ───────────────────────────────────────────────────────────

@app.route("/api/search", methods=["POST"])
def search_business():
    data  = request.get_json()
    query = data.get("query", "").strip()
    if not query:
        return jsonify({"error": "No query provided"}), 400

    key = _api_key("google_places")
    if not key:
        return jsonify({"error": "NO_API_KEY"}), 200

    encoded      = urllib.parse.quote(query)
    search_result = _fetch(
        f"https://maps.googleapis.com/maps/api/place/textsearch/json?query={encoded}&key={key}"
    )
    if "error" in search_result:
        return jsonify({"error": search_result["error"]}), 500

    results = search_result.get("results", [])
    if not results:
        return jsonify({"error": "NOT_FOUND"}), 200

    place_id = results[0]["place_id"]
    fields   = (
        "name,types,editorial_summary,formatted_address,"
        "formatted_phone_number,website,opening_hours,reviews,rating,user_ratings_total"
    )
    details = _fetch(
        f"https://maps.googleapis.com/maps/api/place/details/json"
        f"?place_id={place_id}&fields={fields}&key={key}"
    )
    if "error" in details:
        return jsonify({"error": details["error"]}), 500

    place    = details.get("result", {})
    business = {
        "name":         place.get("name", ""),
        "types":        place.get("types", []),
        "description":  place.get("editorial_summary", {}).get("overview", ""),
        "address":      place.get("formatted_address", ""),
        "phone":        place.get("formatted_phone_number", ""),
        "website":      place.get("website", ""),
        "hours":        place.get("opening_hours", {}).get("weekday_text", []),
        "rating":       place.get("rating", 0),
        "review_count": place.get("user_ratings_total", 0),
        "reviews": [
            {"text": r.get("text", "")[:200], "author": r.get("author_name", ""), "rating": r.get("rating", 0)}
            for r in place.get("reviews", [])[:3]
        ],
    }
    return jsonify({"business": business})


# ── Validate ────────────────────────────────────────────────────────────────

@app.route("/api/validate", methods=["POST"])
def validate_credentials():
    data     = request.get_json()
    platform = data.get("platform", "")
    creds    = data.get("credentials", {})
    creds    = _fill_from_settings(platform, creds)
    try:
        publisher = _get_publisher(platform, creds)
        ok, message = publisher.validate()
        return jsonify({"ok": ok, "message": message})
    except Exception as e:
        return jsonify({"ok": False, "message": str(e)})


@app.route("/api/webflow/sites", methods=["POST"])
def list_webflow_sites():
    data  = request.get_json()
    token = (data.get("token", "")
             or settings_store.get("api_keys.webflow_token", "")
             or settings_store.get("oauth_tokens.webflow_token", ""))
    if not token:
        return jsonify({"sites": []})
    try:
        from publishers.webflow import WebflowPublisher
        pub = WebflowPublisher(token)
        return jsonify({"sites": pub.list_sites()})
    except Exception as e:
        return jsonify({"sites": [], "error": str(e)})


# ── Create ──────────────────────────────────────────────────────────────────

@app.route("/api/create", methods=["POST"])
def create_website():
    data         = request.get_json()
    description  = data.get("description", "").strip()
    platform     = data.get("platform", "")
    creds        = data.get("credentials", {})
    style        = data.get("style", None)
    logo_data    = data.get("logo", None)
    website_type = data.get("website_type", "")

    if not description:
        return jsonify({"error": "Please describe your business first."}), 400
    if not platform:
        return jsonify({"error": "Please select a platform."}), 400

    creds = _fill_from_settings(platform, creds)

    anthropic_key = _api_key("anthropic")
    if anthropic_key:
        os.environ["ANTHROPIC_API_KEY"] = anthropic_key

    from ai_content import generate_site_content
    content = generate_site_content(description, platform, style=style, website_type=website_type)
    if logo_data:
        content["logo_data_url"] = logo_data

    try:
        publisher = _get_publisher(platform, creds)
        result    = publisher.publish(content)
    except Exception as e:
        notifications_store.add("build_error", "Build failed",
                                f"{content.get('business_name','Site')} failed on {platform}: {e}")
        return jsonify({"error": f"Publisher error: {e}"}), 500

    preview_url = None
    if platform == "framer" and "zip_bytes" in result:
        preview_url     = _store_preview(result["zip_bytes"])
        result["zip_b64"] = base64.b64encode(result["zip_bytes"]).decode()
        del result["zip_bytes"]

    result["content"] = content
    if preview_url:
        result["preview_url"] = preview_url

    build_id = str(uuid.uuid4())[:8]
    _save_build({
        "id":           build_id,
        "date":         datetime.datetime.now().isoformat(),
        "business_name": content.get("business_name", "Unknown"),
        "platform":     platform,
        "website_type": website_type,
        "success":      result.get("success", False),
        "url":          result.get("url", ""),
        "note":         result.get("note", ""),
        "style":        style,
    })
    result["build_id"] = build_id

    bname = content.get("business_name", "Your site")
    if result.get("success"):
        notifications_store.add("build_success", "Build complete",
                                f"{bname} was built on {platform.title()}.",
                                result.get("url", ""))
    else:
        notifications_store.add("build_warning", "Build finished with warnings",
                                f"{bname} on {platform.title()} completed with some issues.")

    return jsonify(result)


@app.route("/api/download-zip", methods=["POST"])
def download_zip():
    data      = request.get_json()
    description = data.get("description", "My Website")
    platform  = data.get("platform", "framer")
    style     = data.get("style", None)
    logo_data = data.get("logo", None)

    anthropic_key = _api_key("anthropic")
    if anthropic_key:
        os.environ["ANTHROPIC_API_KEY"] = anthropic_key

    from ai_content import generate_site_content
    content = generate_site_content(description, platform, style=style)
    if logo_data:
        content["logo_data_url"] = logo_data

    from publishers.html_export import HtmlExportPublisher
    result = HtmlExportPublisher().publish(content)

    name = content.get("business_name", "website").replace(" ", "-").lower()
    buf  = io.BytesIO(result["zip_bytes"])
    buf.seek(0)
    return send_file(buf, mimetype="application/zip", as_attachment=True,
                     download_name=f"{name}-website.zip")


# ── Preview ─────────────────────────────────────────────────────────────────

@app.route("/preview/<build_id>")
def preview_site(build_id):
    preview_path = os.path.join(PREVIEWS_DIR, build_id, "index.html")
    if not os.path.exists(preview_path):
        return "Preview not found or expired.", 404
    with open(preview_path, encoding="utf-8") as f:
        return f.read(), 200, {"Content-Type": "text/html; charset=utf-8"}


# ── Builds API ───────────────────────────────────────────────────────────────

@app.route("/api/builds")
def get_builds():
    return jsonify(_load_builds())


@app.route("/api/builds/<build_id>", methods=["DELETE"])
def delete_build(build_id):
    builds = [b for b in _load_builds() if b.get("id") != build_id]
    with open(BUILDS_FILE, "w", encoding="utf-8") as f:
        json.dump(builds, f, indent=2)
    return jsonify({"ok": True})


# ── Legacy ───────────────────────────────────────────────────────────────────

@app.route("/api/generate", methods=["POST"])
def generate_guide():
    data     = request.get_json()
    business = data.get("business", {})
    platform = data.get("platform", "")
    if not business or not platform:
        return jsonify({"error": "Missing data"}), 400

    from generators.shopify      import generate_shopify
    from generators.webflow      import generate_webflow
    from generators.wix          import generate_wix
    from generators.wix_ecommerce import generate_wix_ecommerce
    from generators.framer       import generate_framer

    fn = {"shopify": generate_shopify, "webflow": generate_webflow, "wix": generate_wix,
          "wix_ecommerce": generate_wix_ecommerce, "framer": generate_framer}.get(platform)
    if not fn:
        return jsonify({"error": f"Unknown platform: {platform}"}), 400
    return jsonify({"output": fn(business), "platform": platform})


# ── Helpers ──────────────────────────────────────────────────────────────────

def _fetch(url: str) -> dict:
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            return json.loads(r.read().decode())
    except Exception as e:
        return {"error": str(e)}


def _fill_from_settings(platform: str, creds: dict) -> dict:
    creds = dict(creds)
    s  = settings_store.load()["api_keys"]
    ot = settings_store.load().get("oauth_tokens", {})
    if platform == "shopify":
        if not creds.get("shop_domain"):  creds["shop_domain"]  = ot.get("shopify_shop", "")  or s.get("shopify_domain", "")
        if not creds.get("access_token"): creds["access_token"] = ot.get("shopify_token", "") or s.get("shopify_token", "")
    elif platform == "webflow":
        if not creds.get("api_token"):    creds["api_token"]    = ot.get("webflow_token", "") or s.get("webflow_token", "")
    elif platform in ("wix", "wix_ecommerce"):
        if not creds.get("api_key"):      creds["api_key"]      = s.get("wix_api_key", "")
        if not creds.get("site_id"):      creds["site_id"]      = s.get("wix_site_id", "")
    return creds


def _get_publisher(platform: str, creds: dict):
    if platform == "shopify":
        from publishers.shopify import ShopifyPublisher
        return ShopifyPublisher(creds.get("shop_domain", ""), creds.get("access_token", ""))
    if platform == "webflow":
        from publishers.webflow import WebflowPublisher
        return WebflowPublisher(creds.get("api_token", ""), creds.get("site_id") or None)
    if platform in ("wix", "wix_ecommerce"):
        from publishers.wix import WixPublisher
        return WixPublisher(creds.get("api_key", ""), creds.get("site_id") or None)
    if platform == "framer":
        from publishers.html_export import HtmlExportPublisher
        return HtmlExportPublisher()
    raise ValueError(f"Unknown platform: {platform}")


def _store_preview(zip_bytes: bytes) -> str | None:
    import zipfile
    build_id    = str(uuid.uuid4())[:8]
    preview_dir = os.path.join(PREVIEWS_DIR, build_id)
    os.makedirs(preview_dir, exist_ok=True)
    try:
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            zf.extractall(preview_dir)
        return f"/preview/{build_id}"
    except Exception:
        return None


if __name__ == "__main__":
    app.run(debug=True, port=5000)
