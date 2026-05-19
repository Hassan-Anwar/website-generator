"""
AI-powered website content generator.
Uses Claude API if ANTHROPIC_API_KEY is set, otherwise falls back to smart templates.
"""

import os
import json
import re

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")


def generate_site_content(description: str, platform: str, style: dict = None, website_type: str = "") -> dict:
    """
    Given a plain-English business description, return a structured dict of
    website content (pages, copy, branding, products if needed).
    style: optional dict with mood, primary_color, accent_color, heading_font, body_font.
    """
    if ANTHROPIC_API_KEY:
        return _generate_with_claude(description, platform, style, website_type)
    return _generate_with_templates(description, platform, style)


def _generate_with_claude(description: str, platform: str, style: dict = None, website_type: str = "") -> dict:
    """Call Claude API to generate rich, tailored website content."""
    try:
        import anthropic

        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

        is_ecom = platform in ("shopify", "wix_ecommerce")

        style_instruction = ""
        if style:
            mood = style.get("mood_name") or style.get("mood", "")
            primary = style.get("primary_color", "")
            accent = style.get("accent_color", "")
            heading_font = style.get("heading_font", "")
            body_font = style.get("body_font", "")
            parts = []
            if mood: parts.append(f"Style mood: {mood}")
            if primary: parts.append(f"Primary colour: {primary}")
            if accent: parts.append(f"Accent colour: {accent}")
            if heading_font: parts.append(f"Heading font: {heading_font}")
            if body_font: parts.append(f"Body font: {body_font}")
            if parts:
                style_instruction = "\nUser's design preferences (use these colours and fonts in the output):\n" + "\n".join(f"- {p}" for p in parts)

        prompt = f"""You are a professional web copywriter and brand strategist.
A user wants to create a website. Here is their description:

"{description}"

Platform: {platform}
Is ecommerce: {is_ecom}
Website type: {website_type or 'general'}{style_instruction}

Generate complete, professional website content as a JSON object with this exact structure:

{{
  "business_name": "...",
  "tagline": "...",
  "primary_color": "#hex",
  "accent_color": "#hex",
  "heading_font": "Google Font name",
  "body_font": "Google Font name",
  "pages": {{
    "home": {{
      "hero_headline": "...",
      "hero_subheadline": "...",
      "cta_text": "...",
      "features": [
        {{"title": "...", "body": "..."}},
        {{"title": "...", "body": "..."}},
        {{"title": "...", "body": "..."}}
      ],
      "about_snippet": "..."
    }},
    "about": {{
      "headline": "...",
      "body": "2-3 paragraph HTML string about the business",
      "values": [
        {{"title": "...", "body": "..."}},
        {{"title": "...", "body": "..."}},
        {{"title": "...", "body": "..."}}
      ]
    }},
    "services": [
      {{"name": "...", "description": "...", "price": "..."}},
      {{"name": "...", "description": "...", "price": "..."}},
      {{"name": "...", "description": "...", "price": "..."}}
    ],
    "contact": {{
      "headline": "...",
      "body": "..."
    }}
  }},
  "products": [
    {{"title": "...", "description": "...", "price": "9.99", "category": "..."}},
    {{"title": "...", "description": "...", "price": "9.99", "category": "..."}}
  ],
  "collections": ["...", "..."],
  "meta_description": "..."
}}

Rules:
- Write real, specific copy — no lorem ipsum, no placeholders
- Derive everything from the user's description
- Choose colours that match the industry/mood
- Products array: populate with 3-5 items if ecommerce, else empty array
- Collections: 2-3 product categories if ecommerce, else empty array
- Return ONLY the JSON object, no markdown fences or explanation
"""

        message = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}],
        )

        raw = message.content[0].text.strip()
        # Strip any accidental markdown fences
        raw = re.sub(r"^```[a-z]*\n?", "", raw)
        raw = re.sub(r"\n?```$", "", raw)
        return json.loads(raw)

    except Exception as e:
        print(f"[Claude API error] {e} — falling back to templates")
        return _generate_with_templates(description, platform, style)


def _generate_with_templates(description: str, platform: str, style: dict = None) -> dict:
    """Smart template fallback — parses key words from the description."""
    desc_lower = description.lower()

    # Detect business type
    btype = _detect_type(desc_lower)
    name = _extract_name(description)
    is_ecom = platform in ("shopify", "wix_ecommerce")

    colors = _colors_for_type(btype)
    fonts = _fonts_for_type(btype)
    tagline = _tagline_for_type(btype, name)
    services = _services_for_type(btype)
    products = _products_for_type(btype) if is_ecom else []
    collections = _collections_for_type(btype) if is_ecom else []

    # Override colours and fonts with user style preferences
    primary_color = colors[0]
    accent_color = colors[1]
    heading_font = fonts[0]
    body_font = fonts[1]
    if style:
        if style.get("primary_color"): primary_color = style["primary_color"]
        if style.get("accent_color"):  accent_color  = style["accent_color"]
        if style.get("heading_font"):  heading_font  = style["heading_font"]
        if style.get("body_font"):     body_font     = style["body_font"]

    return {
        "business_name": name,
        "tagline": tagline,
        "primary_color": primary_color,
        "accent_color": accent_color,
        "heading_font": heading_font,
        "body_font": body_font,
        "pages": {
            "home": {
                "hero_headline": f"Welcome to {name}",
                "hero_subheadline": description[:120] if len(description) > 20 else tagline,
                "cta_text": "Get Started" if not is_ecom else "Shop Now",
                "features": _features_for_type(btype),
                "about_snippet": f"{name} is dedicated to providing exceptional {btype.replace('_', ' ')} services. We combine expertise with genuine care to deliver results you'll love.",
            },
            "about": {
                "headline": f"About {name}",
                "body": (
                    f"<p>{name} was built on a simple belief: that every customer deserves the very best. "
                    f"We bring passion, expertise, and a commitment to quality to everything we do.</p>"
                    f"<p>Whether you're a first-time visitor or a returning customer, our team is here to ensure "
                    f"your experience exceeds expectations. We take pride in every detail.</p>"
                    f"<p>Serving our community with integrity and excellence — that's the {name} promise.</p>"
                ),
                "values": [
                    {"title": "Quality First", "body": "We never compromise on the standards we set for ourselves."},
                    {"title": "Customer Care", "body": "Every customer is treated like a valued partner in our journey."},
                    {"title": "Expertise", "body": "Years of experience and a passion for what we do, in every interaction."},
                ],
            },
            "services": services,
            "contact": {
                "headline": f"Get in Touch with {name}",
                "body": "We'd love to hear from you. Fill in the form below or reach out directly.",
            },
        },
        "products": products,
        "collections": collections,
        "meta_description": f"{name} — {tagline} Contact us today.",
    }


# ── Helpers ──────────────────────────────────────────────────────────────────

def _detect_type(desc: str) -> str:
    keywords = {
        "hair": "hair_salon", "salon": "beauty_salon", "beauty": "beauty_salon",
        "spa": "spa", "massage": "spa", "nail": "beauty_salon",
        "restaurant": "restaurant", "cafe": "cafe", "coffee": "cafe",
        "bakery": "bakery", "pastry": "bakery", "bread": "bakery",
        "gym": "gym", "fitness": "gym", "yoga": "gym", "pilates": "gym",
        "dentist": "dentist", "dental": "dentist", "teeth": "dentist",
        "doctor": "medical", "clinic": "medical", "health": "medical",
        "lawyer": "law", "legal": "law", "solicitor": "law",
        "clothing": "clothing", "fashion": "clothing", "apparel": "clothing",
        "shoes": "shoe_store", "footwear": "shoe_store",
        "jewel": "jewelry", "jewellery": "jewelry",
        "flower": "florist", "florist": "florist",
        "hotel": "hotel", "bed and breakfast": "hotel", "b&b": "hotel",
        "real estate": "real_estate", "property": "real_estate", "estate agent": "real_estate",
        "tech": "tech", "software": "tech", "app": "tech", "digital": "tech",
        "food": "food_store", "grocery": "food_store", "organic": "food_store",
        "pet": "pet_store", "dog": "pet_store", "cat": "pet_store",
        "furniture": "furniture", "interior": "furniture", "home decor": "furniture",
        "photography": "photography", "photographer": "photography",
        "music": "music", "band": "music", "studio": "music",
        "art": "art", "gallery": "art", "artist": "art",
        "accountant": "accounting", "accounting": "accounting", "finance": "accounting",
        "tutor": "education", "school": "education", "academy": "education",
        "consulting": "consulting", "consultant": "consulting", "agency": "consulting",
    }
    for kw, btype in keywords.items():
        if kw in desc:
            return btype
    return "business"


def _extract_name(description: str) -> str:
    """Try to pull a business name from the description (first quoted string or first few words)."""
    # Look for quoted name
    m = re.search(r'["\']([^"\']{2,40})["\']', description)
    if m:
        return m.group(1)
    # Look for "called X" or "named X"
    m = re.search(r'(?:called|named|is|:)\s+([A-Z][A-Za-z &\'-]{2,30})', description)
    if m:
        return m.group(1).strip()
    # Capitalised words at start
    words = description.split()
    caps = []
    for w in words[:6]:
        clean = w.strip(",.!?")
        if clean and clean[0].isupper():
            caps.append(clean)
        else:
            break
    if caps:
        return " ".join(caps)
    return "My Business"


def _colors_for_type(btype: str) -> tuple:
    m = {
        "restaurant": ("#C0392B", "#FDF3EC"),
        "cafe": ("#6F4E37", "#FFF8F0"),
        "bakery": ("#D4A373", "#FAEDCD"),
        "hair_salon": ("#8E44AD", "#F5EEF8"),
        "beauty_salon": ("#C9A0DC", "#FFF0F8"),
        "spa": ("#457B9D", "#EEF6FB"),
        "gym": ("#E74C3C", "#1C1C1C"),
        "dentist": ("#2980B9", "#EBF5FB"),
        "medical": ("#1A5276", "#EAF2FF"),
        "law": ("#1C2833", "#F2F3F4"),
        "clothing": ("#2C3E50", "#ECF0F1"),
        "shoe_store": ("#784212", "#FEF9E7"),
        "jewelry": ("#C9A84C", "#FFFFF0"),
        "florist": ("#27AE60", "#F0FFF4"),
        "hotel": ("#1C2833", "#F8F6F0"),
        "real_estate": ("#154360", "#EBF5FB"),
        "tech": ("#6366F1", "#EEF2FF"),
        "food_store": ("#196F3D", "#EAFAF1"),
        "pet_store": ("#F39C12", "#FEF9E7"),
        "furniture": ("#784212", "#FDF2E9"),
        "photography": ("#2C3E50", "#F8F9FA"),
        "music": ("#6C3483", "#F5EEF8"),
        "art": ("#E74C3C", "#FFF5F5"),
        "accounting": ("#1A5276", "#EAF2FF"),
        "education": ("#1E8449", "#EAFAF1"),
        "consulting": ("#2E4057", "#EBF5FB"),
    }
    return m.get(btype, ("#2563EB", "#F0F4FF"))


def _fonts_for_type(btype: str) -> tuple:
    if btype in ("jewelry", "hotel", "spa", "art"):
        return ("Playfair Display", "Lato")
    if btype in ("gym", "tech", "consulting"):
        return ("Montserrat", "Inter")
    if btype in ("restaurant", "cafe", "bakery"):
        return ("Merriweather", "Source Sans Pro")
    if btype in ("law", "accounting", "real_estate", "medical"):
        return ("EB Garamond", "Source Sans Pro")
    return ("Poppins", "Inter")


def _tagline_for_type(btype: str, name: str) -> str:
    m = {
        "restaurant": "Exceptional dining, every visit.",
        "cafe": "Your perfect cup, every morning.",
        "bakery": "Freshly baked with love.",
        "hair_salon": "Where style meets confidence.",
        "beauty_salon": "Beauty reimagined, just for you.",
        "spa": "Unwind. Restore. Renew.",
        "gym": "Transform your body. Transform your life.",
        "dentist": "Bright smiles, happy lives.",
        "medical": "Your health is our priority.",
        "law": "Expert legal guidance you can trust.",
        "clothing": "Dress the life you want.",
        "jewelry": "Crafted for life's finest moments.",
        "florist": "Where every bloom tells a story.",
        "hotel": "Your home away from home.",
        "real_estate": "Find your perfect place.",
        "tech": "Building tomorrow, today.",
        "food_store": "Quality you can taste.",
        "pet_store": "Because they deserve the best.",
        "furniture": "Beautiful spaces, beautifully made.",
        "photography": "Capturing moments that matter.",
        "music": "Feel the music. Live the experience.",
        "art": "Art that speaks to your soul.",
        "accounting": "Your finances, expertly handled.",
        "education": "Empowering minds, shaping futures.",
        "consulting": "Strategy that drives results.",
    }
    return m.get(btype, f"Welcome to {name}.")


def _services_for_type(btype: str) -> list:
    m = {
        "hair_salon": [
            {"name": "Haircut & Style", "description": "Precision cuts tailored to your face shape and style.", "price": "From £35"},
            {"name": "Colour & Highlights", "description": "Full colour, balayage, highlights and toning.", "price": "From £65"},
            {"name": "Blowdry & Finish", "description": "Professional blowdry and styling for any occasion.", "price": "From £25"},
            {"name": "Treatments", "description": "Deep conditioning and repair treatments for healthy hair.", "price": "From £20"},
        ],
        "beauty_salon": [
            {"name": "Facial", "description": "Customised facials for glowing, healthy skin.", "price": "From £45"},
            {"name": "Manicure & Pedicure", "description": "Classic and gel nail services.", "price": "From £20"},
            {"name": "Waxing", "description": "Full-body waxing with premium products.", "price": "From £15"},
            {"name": "Makeup", "description": "Professional makeup for events and everyday.", "price": "From £60"},
        ],
        "spa": [
            {"name": "Swedish Massage", "description": "Full body relaxation massage — 60 or 90 minutes.", "price": "From £55"},
            {"name": "Deep Tissue Massage", "description": "Targeted muscle relief and tension release.", "price": "From £65"},
            {"name": "Luxury Facial", "description": "Premium skincare facial using top-tier products.", "price": "From £70"},
            {"name": "Couples Package", "description": "Shared wellness experience for two.", "price": "From £130"},
        ],
        "gym": [
            {"name": "Personal Training", "description": "One-to-one sessions tailored to your goals.", "price": "From £40/session"},
            {"name": "Group Classes", "description": "HIIT, yoga, spin and more — included with membership.", "price": "Included"},
            {"name": "Membership", "description": "Flexible monthly and annual plans.", "price": "From £30/mo"},
            {"name": "Nutrition Coaching", "description": "Expert dietary guidance to fuel your training.", "price": "From £50"},
        ],
        "restaurant": [
            {"name": "Dine In", "description": "Experience our full menu in a warm atmosphere.", "price": ""},
            {"name": "Takeaway", "description": "Order online or by phone for collection.", "price": ""},
            {"name": "Private Dining", "description": "Book our private room for special occasions.", "price": ""},
            {"name": "Catering", "description": "Professional catering for events.", "price": ""},
        ],
        "dentist": [
            {"name": "General Check-Up", "description": "Routine examination and preventive care.", "price": "From £60"},
            {"name": "Teeth Whitening", "description": "Professional whitening for a brighter smile.", "price": "From £300"},
            {"name": "Orthodontics", "description": "Braces and clear aligner treatments.", "price": "From £1,500"},
            {"name": "Emergency Care", "description": "Same-day appointments for urgent needs.", "price": "From £80"},
        ],
        "law": [
            {"name": "Consultation", "description": "Initial consultation to understand your legal needs.", "price": "Free / £150"},
            {"name": "Contracts & Agreements", "description": "Drafting and reviewing legally binding documents.", "price": "From £300"},
            {"name": "Dispute Resolution", "description": "Expert representation in disputes and negotiations.", "price": "POA"},
            {"name": "Ongoing Retainer", "description": "Regular legal support for your business or personal needs.", "price": "From £200/mo"},
        ],
    }
    default = [
        {"name": "Consultation", "description": "Book a free consultation to discuss your needs.", "price": "Free"},
        {"name": "Core Service", "description": "Our primary service, delivered with expertise.", "price": "POA"},
        {"name": "Premium Package", "description": "A comprehensive package for the best results.", "price": "POA"},
        {"name": "Ongoing Support", "description": "Continued support to ensure satisfaction.", "price": "From £50/mo"},
    ]
    return m.get(btype, default)


def _features_for_type(btype: str) -> list:
    m = {
        "hair_salon": [
            {"title": "Expert Stylists", "body": "Our team of skilled stylists are trained in the latest techniques."},
            {"title": "Premium Products", "body": "We use only the finest professional haircare brands."},
            {"title": "Easy Booking", "body": "Book online or call — same-week appointments available."},
        ],
        "restaurant": [
            {"title": "Fresh Ingredients", "body": "Locally sourced, seasonal produce used in every dish."},
            {"title": "Warm Atmosphere", "body": "A welcoming space perfect for any occasion."},
            {"title": "Award-Winning Menu", "body": "Dishes crafted with passion by our experienced kitchen team."},
        ],
        "gym": [
            {"title": "Modern Equipment", "body": "State-of-the-art machines across our full-facility gym."},
            {"title": "Expert Trainers", "body": "Certified coaches to guide every stage of your fitness journey."},
            {"title": "Flexible Hours", "body": "Open early and late — training that fits your schedule."},
        ],
        "tech": [
            {"title": "Cutting-Edge Solutions", "body": "We build with the latest technologies for lasting results."},
            {"title": "Dedicated Team", "body": "Experienced engineers and designers who care about quality."},
            {"title": "Ongoing Support", "body": "We're with you from concept to launch — and beyond."},
        ],
    }
    return m.get(btype, [
        {"title": "Quality Service", "body": "We hold ourselves to the highest professional standards."},
        {"title": "Expert Team", "body": "Years of experience and a genuine passion for what we do."},
        {"title": "Customer First", "body": "Your satisfaction is our ultimate measure of success."},
    ])


def _products_for_type(btype: str) -> list:
    m = {
        "clothing": [
            {"title": "Classic White Tee", "description": "Premium 100% cotton essential.", "price": "29.99", "category": "Tops"},
            {"title": "Slim Fit Chinos", "description": "Versatile chinos in three colours.", "price": "59.99", "category": "Bottoms"},
            {"title": "Leather Jacket", "description": "Genuine leather — timeless style.", "price": "149.99", "category": "Outerwear"},
            {"title": "Linen Shirt", "description": "Breathable summer essential.", "price": "44.99", "category": "Tops"},
        ],
        "bakery": [
            {"title": "Sourdough Loaf", "description": "Long-fermented sourdough with a golden crust.", "price": "5.50", "category": "Bread"},
            {"title": "Croissant", "description": "Buttery, flaky layers baked fresh each morning.", "price": "2.80", "category": "Pastries"},
            {"title": "Cinnamon Roll", "description": "Soft, sticky and generously spiced.", "price": "3.20", "category": "Pastries"},
            {"title": "Celebration Cake", "description": "Custom celebration cakes — order 48hrs ahead.", "price": "45.00", "category": "Cakes"},
        ],
        "food_store": [
            {"title": "Organic Olive Oil", "description": "Cold-pressed, extra virgin from small farms.", "price": "12.99", "category": "Pantry"},
            {"title": "Wild Honey", "description": "Raw, unfiltered wildflower honey.", "price": "8.99", "category": "Pantry"},
            {"title": "Artisan Pasta", "description": "Bronze-cut pasta made with durum wheat.", "price": "4.50", "category": "Pantry"},
            {"title": "Seasonal Veg Box", "description": "Locally grown vegetables, weekly delivery.", "price": "18.00", "category": "Fresh"},
        ],
        "pet_store": [
            {"title": "Premium Dog Food", "description": "Grain-free, high-protein recipe.", "price": "32.99", "category": "Dog"},
            {"title": "Cat Scratching Tower", "description": "Multi-level play and scratch post.", "price": "44.99", "category": "Cat"},
            {"title": "Leather Dog Lead", "description": "Durable, hand-stitched leather lead.", "price": "19.99", "category": "Dog"},
            {"title": "Interactive Puzzle Toy", "description": "Mental stimulation toy for dogs.", "price": "14.99", "category": "Toys"},
        ],
    }
    return m.get(btype, [
        {"title": "Product One", "description": "Our most popular product.", "price": "19.99", "category": "Featured"},
        {"title": "Product Two", "description": "A customer favourite.", "price": "29.99", "category": "Featured"},
        {"title": "Product Three", "description": "Premium quality item.", "price": "49.99", "category": "Premium"},
    ])


def _collections_for_type(btype: str) -> list:
    m = {
        "clothing": ["Women's", "Men's", "Accessories", "Sale"],
        "bakery": ["Bread", "Pastries", "Cakes", "Seasonal"],
        "food_store": ["Fresh Produce", "Pantry", "Drinks", "Special Offers"],
        "pet_store": ["Dogs", "Cats", "Small Pets", "Treats & Toys"],
        "jewelry": ["Necklaces", "Rings", "Earrings", "Gift Sets"],
        "furniture": ["Living Room", "Bedroom", "Kitchen & Dining", "Outdoor"],
    }
    return m.get(btype, ["Featured", "New Arrivals", "Special Offers"])
