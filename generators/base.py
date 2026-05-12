"""Shared helpers for all platform generators."""

ECOMMERCE_TYPES = {
    "clothing_store", "shoe_store", "electronics_store", "home_goods_store",
    "furniture_store", "bicycle_store", "book_store", "jewelry_store",
    "pet_store", "hardware_store", "department_store", "shopping_mall",
    "supermarket", "convenience_store", "florist", "gift_shop", "toy_store",
}

ECOMMERCE_KEYWORDS = [
    "shop", "store", "buy online", "delivery", "products",
    "collection", "stock", "order", "purchase",
]

INDUSTRY_COLORS = {
    "restaurant": ("#C0392B", "#E8D5B7"),
    "food": ("#E67E22", "#FDF6EC"),
    "cafe": ("#6F4E37", "#F5E6D3"),
    "bakery": ("#D4A373", "#FAEDCD"),
    "clothing_store": ("#2C3E50", "#ECF0F1"),
    "beauty_salon": ("#C9A0DC", "#F8F0FF"),
    "hair_care": ("#8E44AD", "#F5EEF8"),
    "gym": ("#E74C3C", "#1C1C1C"),
    "fitness": ("#F39C12", "#1A1A2E"),
    "health": ("#27AE60", "#F0FFF4"),
    "dentist": ("#2980B9", "#EBF5FB"),
    "doctor": ("#1A5276", "#EAF2FF"),
    "law": ("#1C2833", "#F2F3F4"),
    "hotel": ("#C9A84C", "#1C1C1C"),
    "spa": ("#A8DADC", "#457B9D"),
    "default": ("#2563EB", "#F8FAFC"),
}


def pick_colors(business):
    types = business.get("types", [])
    desc = (business.get("description") or "").lower()
    name = (business.get("name") or "").lower()
    combined = " ".join(types) + " " + desc + " " + name

    for key, colors in INDUSTRY_COLORS.items():
        if key in combined:
            return colors

    return INDUSTRY_COLORS["default"]


def pick_font_pair(business):
    types = business.get("types", [])
    combined = " ".join(types).lower()

    if any(t in combined for t in ["luxury", "jewelry", "hotel", "spa"]):
        return ("Playfair Display", "Lato")
    if any(t in combined for t in ["gym", "fitness", "sport"]):
        return ("Montserrat", "Open Sans")
    if any(t in combined for t in ["tech", "electronic", "computer"]):
        return ("Inter", "Roboto")
    if any(t in combined for t in ["restaurant", "cafe", "bakery", "food"]):
        return ("Merriweather", "Source Sans Pro")

    return ("Poppins", "Inter")


def derive_tagline(business):
    name = business.get("name", "Your Business")
    types = business.get("types", [])
    desc = business.get("description", "")
    reviews = business.get("reviews", [])

    type_map = {
        "restaurant": "Exceptional dining, every visit.",
        "cafe": "Your perfect cup, every morning.",
        "bakery": "Freshly baked with love.",
        "hair_care": "Where style meets confidence.",
        "beauty_salon": "Beauty reimagined, just for you.",
        "gym": "Transform your body. Transform your life.",
        "health": "Your health, our priority.",
        "dentist": "Bright smiles, happy lives.",
        "clothing_store": "Dress the life you want.",
        "jewelry_store": "Crafted for life's finest moments.",
        "hotel": "Your home away from home.",
        "spa": "Unwind. Restore. Renew.",
        "florist": "Where every bloom tells a story.",
    }

    for t in types:
        if t in type_map:
            return type_map[t]

    if desc:
        words = desc.split()[:6]
        return " ".join(words) + "."

    return f"Welcome to {name}."


def is_ecommerce(business):
    types = set(business.get("types", []))
    desc = (business.get("description") or "").lower()

    if types & ECOMMERCE_TYPES:
        return True

    return any(kw in desc for kw in ECOMMERCE_KEYWORDS)


def humanise_type(types):
    readable = {
        "restaurant": "Restaurant",
        "cafe": "Café",
        "bakery": "Bakery",
        "hair_care": "Hair Salon",
        "beauty_salon": "Beauty Salon",
        "gym": "Gym / Fitness",
        "health": "Health & Wellness",
        "dentist": "Dental Practice",
        "doctor": "Medical Practice",
        "lawyer": "Law Firm",
        "clothing_store": "Clothing Store",
        "shoe_store": "Shoe Store",
        "electronics_store": "Electronics Store",
        "home_goods_store": "Home Goods Store",
        "jewelry_store": "Jewellery Store",
        "pet_store": "Pet Store",
        "florist": "Florist",
        "hotel": "Hotel",
        "spa": "Spa & Wellness",
        "real_estate_agency": "Real Estate Agency",
        "accounting": "Accounting Firm",
    }
    for t in types:
        if t in readable:
            return readable[t]

    if types:
        return types[0].replace("_", " ").title()
    return "Business"


def infer_services(business):
    types = business.get("types", [])
    combined = " ".join(types).lower()
    name = (business.get("name") or "").lower()

    service_map = {
        "hair_care": [
            ("Haircut & Style", "Precision cuts tailored to your face shape and preferences."),
            ("Colour & Highlights", "Full colour, balayage, highlights, and toning services."),
            ("Blowdry & Finish", "Professional blowdry and styling for any occasion."),
            ("Treatment & Conditioning", "Deep conditioning and repair treatments for healthy hair."),
        ],
        "beauty_salon": [
            ("Facials", "Customised facials for glowing, healthy skin."),
            ("Manicure & Pedicure", "Classic and gel nail services for hands and feet."),
            ("Waxing", "Full-body waxing with premium products."),
            ("Makeup", "Professional makeup for weddings, events, and everyday looks."),
        ],
        "gym": [
            ("Personal Training", "One-on-one sessions tailored to your fitness goals."),
            ("Group Classes", "High-energy classes including HIIT, yoga, and spin."),
            ("Membership", "Flexible monthly and annual memberships."),
            ("Nutrition Coaching", "Expert guidance to fuel your fitness journey."),
        ],
        "dentist": [
            ("General Dentistry", "Routine check-ups, fillings, and preventive care."),
            ("Teeth Whitening", "Professional whitening for a brighter smile."),
            ("Orthodontics", "Braces and clear aligner treatments."),
            ("Emergency Dental Care", "Same-day appointments for urgent dental needs."),
        ],
        "restaurant": [
            ("Dine In", "Experience our full menu in a warm, welcoming atmosphere."),
            ("Takeaway", "Enjoy our dishes at home — order online or by phone."),
            ("Private Dining", "Book our private room for special occasions and events."),
            ("Catering", "Professional catering for corporate and private events."),
        ],
        "spa": [
            ("Massage Therapy", "Swedish, deep tissue, and hot stone massages."),
            ("Facials", "Luxury facials using premium skincare products."),
            ("Body Treatments", "Wraps, scrubs, and detox therapies."),
            ("Couples Packages", "Shared wellness experiences for two."),
        ],
    }

    for t in types:
        if t in service_map:
            return service_map[t]

    return [
        ("Consultation", "Book a free consultation to discuss your needs."),
        ("Core Service", "Our primary service, delivered with expertise and care."),
        ("Premium Package", "A comprehensive package for the best results."),
        ("Ongoing Support", "Continued support to ensure your satisfaction."),
    ]
