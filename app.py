import os
import json
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import urllib.request
import urllib.parse
import urllib.error

load_dotenv()

app = Flask(__name__)

GOOGLE_PLACES_API_KEY = os.getenv("GOOGLE_PLACES_API_KEY", "")


def fetch_url(url):
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return json.loads(response.read().decode())
    except urllib.error.URLError as e:
        return {"error": str(e)}


@app.route("/")
def index():
    return render_template("index.html")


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
        "formatted_phone_number,website,opening_hours,photos,"
        "reviews,rating,user_ratings_total"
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
        "photos": [
            f"https://maps.googleapis.com/maps/api/place/photo"
            f"?maxwidth=800&photo_reference={p['photo_reference']}&key={GOOGLE_PLACES_API_KEY}"
            for p in place.get("photos", [])[:3]
        ],
    }

    return jsonify({"business": business})


@app.route("/api/generate", methods=["POST"])
def generate():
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

    generator_fn = generators.get(platform)
    if not generator_fn:
        return jsonify({"error": f"Unknown platform: {platform}"}), 400

    result = generator_fn(business)
    return jsonify({"output": result, "platform": platform})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
