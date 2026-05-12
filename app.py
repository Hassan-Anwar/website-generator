import os
import json
import base64
import urllib.request
import urllib.parse
import urllib.error

from flask import Flask, render_template, request, jsonify, send_file, Response
from dotenv import load_dotenv
import io

load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB

GOOGLE_PLACES_API_KEY = os.getenv("GOOGLE_PLACES_API_KEY", "")


# ── Utilities ──────────────────────────────────────────────────────────────────

def fetch_url(url):
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return json.loads(response.read().decode())
    except Exception as e:
        return {"error": str(e)}


# ── Pages ──────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


# ── Google Places search (unchanged from v1) ───────────────────────────────────

@app.route("/api/search", methods=["POST"])
def search_business():
    data = request.get_json()
    query = data.get("query", "").strip()

    if not query:
        return jsonify({"error": "No query provided"}), 400

    if not GOOGLE_PLACES_API_KEY:
        return jsonify({"error": "NO_API_KEY"}), 200

    encoded = urllib.parse.quote(query)
    search_url = (
        f"https://maps.googleapis.com/maps/api/place/textsearch/json"
        f"?query={encoded}&key={GOOGLE_PLACES_API_KEY}"
    )
    search_result = fetch_url(search_url)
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
    details_url = (
        f"https://maps.googleapis.com/maps/api/place/details/json"
        f"?place_id={place_id}&fields={fields}&key={GOOGLE_PLACES_API_KEY}"
    )
    details_result = fetch_url(details_url)
    if "error" in details_result:
        return jsonify({"error": details_result["error"]}), 500

    place = details_result.get("result", {})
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
            {
                "text": r.get("text", "")[:200],
                "author": r.get("author_name", ""),
                "rating": r.get("rating", 0),
            }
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

    try:
        publisher = _get_publisher(platform, creds)
        ok, message = publisher.validate()
        return jsonify({"ok": ok, "message": message})
    except Exception as e:
        return jsonify({"ok": False, "message": str(e)})


# ── List Webflow sites ─────────────────────────────────────────────────────────

@app.route("/api/webflow/sites", methods=["POST"])
def list_webflow_sites():
    data = request.get_json()
    token = data.get("token", "")
    if not token:
        return jsonify({"sites": []})
    try:
        from publishers.webflow import WebflowPublisher
        pub = WebflowPublisher(token)
        sites = pub.list_sites()
        return jsonify({"sites": sites})
    except Exception as e:
        return jsonify({"sites": [], "error": str(e)})


# ── Main create endpoint ───────────────────────────────────────────────────────

@app.route("/api/create", methods=["POST"])
def create_website():
    data = request.get_json()
    description = data.get("description", "").strip()
    platform = data.get("platform", "")
    creds = data.get("credentials", {})

    if not description:
        return jsonify({"error": "Please describe your business first."}), 400
    if not platform:
        return jsonify({"error": "Please select a platform."}), 400

    # 1. Generate content with AI (or templates)
    from ai_content import generate_site_content
    content = generate_site_content(description, platform)

    # 2. Publish to platform
    try:
        publisher = _get_publisher(platform, creds)
        result = publisher.publish(content)
    except Exception as e:
        return jsonify({"error": f"Publisher error: {e}"}), 500

    # For HTML export, encode the ZIP as base64 so it can be downloaded
    if platform == "framer" and "zip_bytes" in result:
        result["zip_b64"] = base64.b64encode(result["zip_bytes"]).decode()
        del result["zip_bytes"]

    result["content"] = content  # Return generated content for display
    return jsonify(result)


# ── ZIP download ───────────────────────────────────────────────────────────────

@app.route("/api/download-zip", methods=["POST"])
def download_zip():
    data = request.get_json()
    description = data.get("description", "My Website")
    platform = data.get("platform", "framer")
    creds = data.get("credentials", {})

    from ai_content import generate_site_content
    content = generate_site_content(description, platform)

    from publishers.html_export import HtmlExportPublisher
    pub = HtmlExportPublisher()
    result = pub.publish(content)

    name = content.get("business_name", "website").replace(" ", "-").lower()
    buf = io.BytesIO(result["zip_bytes"])
    buf.seek(0)
    return send_file(
        buf,
        mimetype="application/zip",
        as_attachment=True,
        download_name=f"{name}-website.zip",
    )


# ── Legacy: setup guide (v1 behaviour) ────────────────────────────────────────

@app.route("/api/generate", methods=["POST"])
def generate_guide():
    data = request.get_json()
    business = data.get("business", {})
    platform = data.get("platform", "")

    if not business or not platform:
        return jsonify({"error": "Missing business data or platform"}), 400

    from generators.shopify import generate_shopify
    from generators.webflow import generate_webflow
    from generators.wix import generate_wix
    from generators.wix_ecommerce import generate_wix_ecommerce
    from generators.framer import generate_framer

    generators = {
        "shopify": generate_shopify,
        "webflow": generate_webflow,
        "wix": generate_wix,
        "wix_ecommerce": generate_wix_ecommerce,
        "framer": generate_framer,
    }
    fn = generators.get(platform)
    if not fn:
        return jsonify({"error": f"Unknown platform: {platform}"}), 400

    result = fn(business)
    return jsonify({"output": result, "platform": platform})


# ── Helper ─────────────────────────────────────────────────────────────────────

def _get_publisher(platform: str, creds: dict):
    if platform == "shopify":
        from publishers.shopify import ShopifyPublisher
        return ShopifyPublisher(
            shop_domain=creds.get("shop_domain", ""),
            access_token=creds.get("access_token", ""),
        )
    if platform == "webflow":
        from publishers.webflow import WebflowPublisher
        return WebflowPublisher(
            api_token=creds.get("api_token", ""),
            site_id=creds.get("site_id") or None,
        )
    if platform in ("wix", "wix_ecommerce"):
        from publishers.wix import WixPublisher
        return WixPublisher(
            api_key=creds.get("api_key", ""),
            site_id=creds.get("site_id") or None,
        )
    if platform == "framer":
        from publishers.html_export import HtmlExportPublisher
        return HtmlExportPublisher()

    raise ValueError(f"Unknown platform: {platform}")


if __name__ == "__main__":
    app.run(debug=True, port=5000)
