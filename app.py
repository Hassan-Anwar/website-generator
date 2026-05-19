import os
import json
import base64
import uuid
import datetime
import urllib.request
import urllib.parse
import urllib.error

from flask import Flask, render_template, request, jsonify, send_file
from dotenv import load_dotenv
import io

load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

import settings_store

BUILDS_FILE = os.path.join(os.path.dirname(__file__), "builds.json")
PREVIEWS_DIR = os.path.join(os.path.dirname(__file__), "previews")


def _api_key(name: str) -> str:
    env_map = {
        "google_places": "GOOGLE_PLACES_API_KEY",
        "anthropic": "ANTHROPIC_API_KEY",
    }
    saved = settings_store.get(f"api_keys.{name}", "")
    if saved:
        return saved
    env_var = env_map.get(name, "")
    return os.getenv(env_var, "") if env_var else ""


# ── Builds history ─────────────────────────────────────────────────────────────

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
    builds = builds[:100]  # keep last 100
    with open(BUILDS_FILE, "w", encoding="utf-8") as f:
        json.dump(builds, f, indent=2)


# ── Pages ──────────────────────────────────────────────────────────────────────

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/creator")
def creator():
    settings = settings_store.load()
    return render_template(
        "index.html",
        default_platform=settings["preferences"].get("default_platform", "framer"),
        default_business=settings["preferences"].get("default_business_name", ""),
    )


@app.route("/settings")
def settings_page():
    settings = settings_store.load()
    return render_template("settings.html", settings=settings)


@app.route("/dashboard")
def dashboard():
    builds = _load_builds()
    return render_template("dashboard.html", builds=builds)


# ── Settings API ───────────────────────────────────────────────────────────────

@app.route("/api/settings", methods=["GET"])
def get_settings():
    s = settings_store.load()
    masked = json.loads(json.dumps(s))
    for k, v in masked["api_keys"].items():
        if v:
            masked["api_keys"][k] = "•" * min(len(v), 8) + v[-4:] if len(v) > 4 else "••••"
    return jsonify(masked)


@app.route("/api/settings", methods=["POST"])
def save_settings():
    data = request.get_json()
    current = settings_store.load()
    if "api_keys" in data:
        for k, v in data["api_keys"].items():
            if v and "•" not in v:
                current["api_keys"][k] = v.strip()
            elif not v:
                current["api_keys"][k] = ""
    if "preferences" in data:
        current["preferences"].update(data["preferences"])
    settings_store.save(current)
    return jsonify({"ok": True, "message": "Settings saved."})


@app.route("/api/settings/clear-key", methods=["POST"])
def clear_key():
    data = request.get_json()
    key = data.get("key", "")
    current = settings_store.load()
    if key in current["api_keys"]:
        current["api_keys"][key] = ""
        settings_store.save(current)
    return jsonify({"ok": True})


@app.route("/api/settings/test", methods=["POST"])
def test_connection():
    data = request.get_json()
    platform = data.get("platform", "")

    try:
        if platform == "google_places":
            key = _api_key("google_places")
            if not key:
                return jsonify({"ok": False, "message": "No Google Places key saved."})
            url = f"https://maps.googleapis.com/maps/api/place/textsearch/json?query=test&key={key}"
            result = _fetch(url)
            ok = result.get("status") in ("OK", "ZERO_RESULTS")
            return jsonify({"ok": ok, "message": "Connected to Google Places API." if ok else result.get("status", "Failed")})

        if platform == "anthropic":
            key = _api_key("anthropic")
            if not key:
                return jsonify({"ok": False, "message": "No Anthropic key saved."})
            import urllib.request as ur
            req = ur.Request(
                "https://api.anthropic.com/v1/models",
                headers={"x-api-key": key, "anthropic-version": "2023-06-01"},
            )
            try:
                with ur.urlopen(req, timeout=8) as r:
                    return jsonify({"ok": True, "message": "Anthropic API key is valid."})
            except urllib.error.HTTPError as e:
                return jsonify({"ok": False, "message": f"Anthropic error: HTTP {e.code}"})

        if platform == "shopify":
            from publishers.shopify import ShopifyPublisher
            domain = settings_store.get("api_keys.shopify_domain", "")
            token = settings_store.get("api_keys.shopify_token", "")
            if not domain or not token:
                return jsonify({"ok": False, "message": "Store domain and token required."})
            pub = ShopifyPublisher(domain, token)
            ok, msg = pub.validate()
            return jsonify({"ok": ok, "message": msg})

        if platform == "webflow":
            from publishers.webflow import WebflowPublisher
            token = settings_store.get("api_keys.webflow_token", "")
            if not token:
                return jsonify({"ok": False, "message": "No Webflow token saved."})
            pub = WebflowPublisher(token)
            ok, msg = pub.validate()
            return jsonify({"ok": ok, "message": msg})

        if platform == "wix":
            from publishers.wix import WixPublisher
            key = settings_store.get("api_keys.wix_api_key", "")
            site_id = settings_store.get("api_keys.wix_site_id", "")
            if not key:
                return jsonify({"ok": False, "message": "No Wix API key saved."})
            pub = WixPublisher(key, site_id or None)
            ok, msg = pub.validate()
            return jsonify({"ok": ok, "message": msg})

        return jsonify({"ok": False, "message": f"Unknown platform: {platform}"})

    except Exception as e:
        return jsonify({"ok": False, "message": str(e)})


# ── Google Places search ───────────────────────────────────────────────────────

@app.route("/api/search", methods=["POST"])
def search_business():
    data = request.get_json()
    query = data.get("query", "").strip()
    if not query:
        return jsonify({"error": "No query provided"}), 400

    key = _api_key("google_places")
    if not key:
        return jsonify({"error": "NO_API_KEY"}), 200

    encoded = urllib.parse.quote(query)
    search_result = _fetch(
        f"https://maps.googleapis.com/maps/api/place/textsearch/json?query={encoded}&key={key}"
    )
    if "error" in search_result:
        return jsonify({"error": search_result["error"]}), 500

    results = search_result.get("results", [])
    if not results:
        return jsonify({"error": "NOT_FOUND"}), 200

    place_id = results[0]["place_id"]
    fields = (
        "name,types,editorial_summary,formatted_address,"
        "formatted_phone_number,website,opening_hours,reviews,rating,user_ratings_total"
    )
    details = _fetch(
        f"https://maps.googleapis.com/maps/api/place/details/json"
        f"?place_id={place_id}&fields={fields}&key={key}"
    )
    if "error" in details:
        return jsonify({"error": details["error"]}), 500

    place = details.get("result", {})
    business = {
        "name": place.get("name", ""),
        "types": place.get("types", []),
        "description": place.get("editorial_summary", {}).get("overview", ""),
        "address": place.get("formatted_address", ""),
        "phone": place.get("formatted_phone_number", ""),
        "website": place.get("website", ""),
        "hours": place.get("opening_hours", {}).get("weekday_text", []),
        "rating": place.get("rating", 0),
        "review_count": place.get("user_ratings_total", 0),
        "reviews": [
            {"text": r.get("text", "")[:200], "author": r.get("author_name", ""), "rating": r.get("rating", 0)}
            for r in place.get("reviews", [])[:3]
        ],
    }
    return jsonify({"business": business})


# ── Validate platform credentials ──────────────────────────────────────────────

@app.route("/api/validate", methods=["POST"])
def validate_credentials():
    data = request.get_json()
    platform = data.get("platform", "")
    creds = data.get("credentials", {})
    creds = _fill_from_settings(platform, creds)
    try:
        publisher = _get_publisher(platform, creds)
        ok, message = publisher.validate()
        return jsonify({"ok": ok, "message": message})
    except Exception as e:
        return jsonify({"ok": False, "message": str(e)})


@app.route("/api/webflow/sites", methods=["POST"])
def list_webflow_sites():
    data = request.get_json()
    token = data.get("token", "") or settings_store.get("api_keys.webflow_token", "")
    if not token:
        return jsonify({"sites": []})
    try:
        from publishers.webflow import WebflowPublisher
        pub = WebflowPublisher(token)
        return jsonify({"sites": pub.list_sites()})
    except Exception as e:
        return jsonify({"sites": [], "error": str(e)})


# ── Main create endpoint ───────────────────────────────────────────────────────

@app.route("/api/create", methods=["POST"])
def create_website():
    data = request.get_json()
    description = data.get("description", "").strip()
    platform = data.get("platform", "")
    creds = data.get("credentials", {})
    style = data.get("style", None)
    logo_data_url = data.get("logo", None)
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

    # Inject logo into content if provided
    if logo_data_url:
        content["logo_data_url"] = logo_data_url

    try:
        publisher = _get_publisher(platform, creds)
        result = publisher.publish(content)
    except Exception as e:
        return jsonify({"error": f"Publisher error: {e}"}), 500

    # Store ZIP for preview if HTML export
    preview_url = None
    if platform == "framer" and "zip_bytes" in result:
        preview_url = _store_preview(result["zip_bytes"], content.get("business_name", "site"))
        result["zip_b64"] = base64.b64encode(result["zip_bytes"]).decode()
        del result["zip_bytes"]

    result["content"] = content
    if preview_url:
        result["preview_url"] = preview_url

    # Save build record
    build_id = str(uuid.uuid4())[:8]
    _save_build({
        "id": build_id,
        "date": datetime.datetime.now().isoformat(),
        "business_name": content.get("business_name", "Unknown"),
        "platform": platform,
        "website_type": website_type,
        "success": result.get("success", False),
        "url": result.get("url", ""),
        "note": result.get("note", ""),
        "style": style,
    })
    result["build_id"] = build_id

    return jsonify(result)


@app.route("/api/download-zip", methods=["POST"])
def download_zip():
    data = request.get_json()
    description = data.get("description", "My Website")
    platform = data.get("platform", "framer")
    style = data.get("style", None)
    logo_data_url = data.get("logo", None)

    anthropic_key = _api_key("anthropic")
    if anthropic_key:
        os.environ["ANTHROPIC_API_KEY"] = anthropic_key

    from ai_content import generate_site_content
    content = generate_site_content(description, platform, style=style)
    if logo_data_url:
        content["logo_data_url"] = logo_data_url

    from publishers.html_export import HtmlExportPublisher
    result = HtmlExportPublisher().publish(content)

    name = content.get("business_name", "website").replace(" ", "-").lower()
    buf = io.BytesIO(result["zip_bytes"])
    buf.seek(0)
    return send_file(buf, mimetype="application/zip", as_attachment=True,
                     download_name=f"{name}-website.zip")


# ── Preview ────────────────────────────────────────────────────────────────────

@app.route("/preview/<build_id>")
def preview_site(build_id):
    """Serve a previously generated HTML site for browser preview."""
    preview_path = os.path.join(PREVIEWS_DIR, build_id, "index.html")
    if not os.path.exists(preview_path):
        return "Preview not found or expired.", 404
    with open(preview_path, encoding="utf-8") as f:
        return f.read(), 200, {"Content-Type": "text/html; charset=utf-8"}


# ── Builds API ─────────────────────────────────────────────────────────────────

@app.route("/api/builds", methods=["GET"])
def get_builds():
    return jsonify(_load_builds())


@app.route("/api/builds/<build_id>", methods=["DELETE"])
def delete_build(build_id):
    builds = _load_builds()
    builds = [b for b in builds if b.get("id") != build_id]
    with open(BUILDS_FILE, "w", encoding="utf-8") as f:
        json.dump(builds, f, indent=2)
    return jsonify({"ok": True})


# ── Legacy setup guide ─────────────────────────────────────────────────────────

@app.route("/api/generate", methods=["POST"])
def generate_guide():
    data = request.get_json()
    business = data.get("business", {})
    platform = data.get("platform", "")
    if not business or not platform:
        return jsonify({"error": "Missing data"}), 400

    from generators.shopify import generate_shopify
    from generators.webflow import generate_webflow
    from generators.wix import generate_wix
    from generators.wix_ecommerce import generate_wix_ecommerce
    from generators.framer import generate_framer

    fn = {"shopify": generate_shopify, "webflow": generate_webflow, "wix": generate_wix,
          "wix_ecommerce": generate_wix_ecommerce, "framer": generate_framer}.get(platform)
    if not fn:
        return jsonify({"error": f"Unknown platform: {platform}"}), 400
    return jsonify({"output": fn(business), "platform": platform})


# ── Helpers ────────────────────────────────────────────────────────────────────

def _fetch(url: str) -> dict:
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            return json.loads(r.read().decode())
    except Exception as e:
        return {"error": str(e)}


def _fill_from_settings(platform: str, creds: dict) -> dict:
    creds = dict(creds)
    s = settings_store.load()["api_keys"]
    if platform == "shopify":
        if not creds.get("shop_domain"):  creds["shop_domain"]  = s.get("shopify_domain", "")
        if not creds.get("access_token"): creds["access_token"] = s.get("shopify_token", "")
    elif platform == "webflow":
        if not creds.get("api_token"):    creds["api_token"]    = s.get("webflow_token", "")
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


def _store_preview(zip_bytes: bytes, business_name: str) -> str:
    """Extract ZIP to a temp preview dir and return the preview URL."""
    import zipfile
    build_id = str(uuid.uuid4())[:8]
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
