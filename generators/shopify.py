from .base import pick_colors, pick_font_pair, derive_tagline, humanise_type, infer_services


def generate_shopify(business):
    name = business.get("name", "Your Store")
    address = business.get("address", "")
    phone = business.get("phone", "")
    hours = business.get("hours", [])
    reviews = business.get("reviews", [])
    rating = business.get("rating", 0)
    review_count = business.get("review_count", 0)
    description = business.get("description", "")
    types = business.get("types", [])

    primary, accent = pick_colors(business)
    heading_font, body_font = pick_font_pair(business)
    tagline = derive_tagline(business)
    biz_type = humanise_type(types)

    theme = _pick_theme(types)
    nav = _build_navigation(types)
    catalogue = _build_catalogue(types)
    apps = _recommend_apps(types)
    copy = _write_copy(business)
    hours_str = "\n".join(f"  {h}" for h in hours) if hours else "  Contact us for hours"

    review_lines = ""
    for r in reviews[:2]:
        excerpt = r["text"][:120].strip()
        if excerpt:
            review_lines += f'  ✦ "{excerpt}..." — {r["author"]}, {r["rating"]}★\n'

    nav_items = "\n".join(f"  - {item}" for item in nav)
    catalogue_md = ""
    for col, items in catalogue:
        catalogue_md += f"  **{col}**\n"
        for item in items:
            catalogue_md += f"    • {item}\n"

    apps_rows = ""
    for app_name, purpose, cost in apps:
        apps_rows += f"  | {app_name} | {purpose} | {cost} |\n"

    steps = _next_steps(name, theme[0])

    return f"""# Shopify Store Setup — {name}

---

## Store Identity

| Field | Value |
|-------|-------|
| **Store Name** | {name} |
| **Tagline** | {tagline} |
| **Business Type** | {biz_type} |
| **Primary Colour** | {primary} |
| **Accent Colour** | {accent} |
| **Heading Font** | {heading_font} |
| **Body Font** | {body_font} |
| **Rating** | {rating}★ ({review_count} reviews) |

---

## Recommended Theme

**{theme[0]}** — {theme[1]}

Free alternative: **{theme[2]}**

---

## Navigation Structure

{nav_items}

---

## Product Catalogue

{catalogue_md}
---

## Key Pages to Create

| Page | Purpose |
|------|---------|
| Home | Hero image, featured collections, trust badges |
| About Us | Brand story, founding year, mission statement |
| FAQ | Shipping, returns, sizing guide |
| Contact | Form, address, phone, map |
| Terms & Privacy | Required for checkout compliance |

---

## Recommended Apps

  | App | Purpose | Cost |
  |-----|---------|------|
{apps_rows}
---

## Pre-Written Store Copy

{copy}

---

## Customer Reviews to Feature

{review_lines or "  No reviews available — add your own testimonials after launch."}

---

## Contact & Location

- **Address**: {address or "Not provided"}
- **Phone**: {phone or "Not provided"}

**Opening Hours**:
{hours_str}

---

## Next Steps

{steps}
"""


def _pick_theme(types):
    combined = " ".join(types).lower()

    if "clothing" in combined or "shoe" in combined or "jewelry" in combined:
        return ("Dawn", "Minimal, image-forward — perfect for fashion and lifestyle brands", "Craft")
    if "electronics" in combined or "hardware" in combined:
        return ("Sense", "Clean grid layout ideal for tech and hardware products", "Refresh")
    if "food" in combined or "grocery" in combined or "supermarket" in combined:
        return ("Spotlight", "Warm, product-focused theme with strong call-to-action sections", "Craft")
    if "furniture" in combined or "home_goods" in combined:
        return ("Crave", "Editorial style with large imagery, great for home and lifestyle", "Dawn")
    if "pet" in combined:
        return ("Colorblock", "Playful, colourful theme that works great for pet products", "Craft")
    if "book" in combined:
        return ("Publisher", "Clean typographic theme suited to books and media", "Dawn")

    return ("Dawn", "Versatile, fast, and mobile-optimised — Shopify's most popular free theme", "Craft")


def _build_navigation(types):
    combined = " ".join(types).lower()

    if "clothing" in combined or "shoe" in combined:
        return ["Home", "Women's", "Men's", "Kids'", "Sale", "About Us", "Contact"]
    if "jewelry" in combined:
        return ["Home", "Necklaces", "Rings", "Earrings", "Bracelets", "Gift Sets", "About", "Contact"]
    if "electronics" in combined:
        return ["Home", "Phones & Tablets", "Computers", "Audio", "Accessories", "Deals", "Support", "Contact"]
    if "food" in combined or "grocery" in combined:
        return ["Home", "Fresh Produce", "Pantry", "Drinks", "Special Offers", "About", "Contact"]
    if "furniture" in combined or "home_goods" in combined:
        return ["Home", "Living Room", "Bedroom", "Kitchen & Dining", "Outdoor", "Sale", "About", "Contact"]
    if "pet" in combined:
        return ["Home", "Dogs", "Cats", "Birds & Small Pets", "Food & Treats", "Accessories", "About", "Contact"]
    if "book" in combined:
        return ["Home", "Fiction", "Non-Fiction", "Children's", "New Arrivals", "Bestsellers", "About", "Contact"]

    return ["Home", "Shop", "New Arrivals", "Sale", "About Us", "Contact"]


def _build_catalogue(types):
    combined = " ".join(types).lower()

    if "clothing" in combined:
        return [
            ("Women's Clothing", ["Tops & Blouses", "Dresses", "Jeans & Trousers", "Jackets & Coats", "Activewear"]),
            ("Men's Clothing", ["T-Shirts & Polos", "Shirts", "Trousers & Chinos", "Jackets", "Sportswear"]),
            ("Accessories", ["Bags", "Belts", "Scarves", "Hats"]),
            ("Sale", ["Up to 50% off — last chance items"]),
        ]
    if "jewelry" in combined:
        return [
            ("Necklaces", ["Pendants", "Chains", "Chokers", "Statement Necklaces"]),
            ("Rings", ["Engagement", "Wedding Bands", "Fashion Rings", "Stackable"]),
            ("Earrings", ["Studs", "Hoops", "Drop & Dangle", "Ear Cuffs"]),
            ("Gift Sets", ["For Her", "For Him", "Couples Sets"]),
        ]
    if "electronics" in combined:
        return [
            ("Phones & Tablets", ["Smartphones", "Tablets", "Cases & Screen Protectors", "Chargers"]),
            ("Audio", ["Headphones", "Earbuds", "Speakers", "Microphones"]),
            ("Computing", ["Laptops", "Desktops", "Peripherals", "Storage"]),
            ("Smart Home", ["Smart Speakers", "Security Cameras", "Smart Lighting"]),
        ]

    return [
        ("Featured Products", ["Bestsellers", "New Arrivals", "Staff Picks"]),
        ("All Products", ["Browse the full catalogue"]),
        ("Special Offers", ["Seasonal deals and promotions"]),
    ]


def _recommend_apps(types):
    combined = " ".join(types).lower()
    base = [
        ("Loox", "Photo reviews with ratings carousel", "Free / $9.99/mo"),
        ("Klaviyo", "Email & SMS marketing automation", "Free up to 500 contacts"),
        ("Tidio", "Live chat + AI chatbot for support", "Free tier available"),
    ]

    if "clothing" in combined or "shoe" in combined:
        base.insert(0, ("Kiwi Sizing", "Smart size guides that reduce returns", "Free / $9.99/mo"))
    elif "food" in combined or "grocery" in combined:
        base.insert(0, ("Zapiet", "Store pickup and local delivery scheduling", "$29.99/mo"))
    elif "electronics" in combined:
        base.insert(0, ("AfterShip", "Order tracking and returns portal", "Free tier"))

    base.append(("ReConvert", "Post-purchase upsells and thank-you page", "Free / $4.99/mo"))
    return base


def _write_copy(business):
    name = business.get("name", "Our Store")
    description = business.get("description", "")
    reviews = business.get("reviews", [])
    types = business.get("types", [])
    biz_type = humanise_type(types)

    para1 = description if description else (
        f"Welcome to {name}, your destination for quality {biz_type.lower()} products. "
        f"We're passionate about delivering exceptional products and an outstanding shopping experience."
    )

    best_review = ""
    for r in reviews:
        if r.get("rating", 0) >= 4 and len(r.get("text", "")) > 40:
            best_review = r["text"][:200]
            break

    para2 = (
        f'Our customers say it best: "{best_review}..."'
        if best_review
        else (
            f"At {name}, we take pride in offering products that meet the highest standards of quality. "
            f"Every item in our collection is carefully selected to ensure you receive nothing but the best."
        )
    )

    para3 = (
        f"Shop with confidence knowing that every purchase is backed by our satisfaction guarantee. "
        f"We offer fast shipping, easy returns, and dedicated customer support — because you deserve the best."
    )

    return f"  {para1}\n\n  {para2}\n\n  {para3}"


def _next_steps(name, theme):
    return f"""  1. Go to **shopify.com** and create a new account
  2. In **Themes**, search for "{theme}" and install it
  3. In **Settings → General**, set your store name to "{name}" and paste the tagline above
  4. In **Settings → Payments**, connect Stripe or PayPal
  5. In **Online Store → Navigation**, create the menu structure listed above
  6. Create **Collections** using the catalogue structure above
  7. Add your products with photos, descriptions, and pricing
  8. Install the recommended apps from the Shopify App Store
  9. Paste the pre-written copy into your homepage sections
  10. Set up your custom domain in **Settings → Domains**

  ↗ Open Shopify: https://www.shopify.com/free-trial"""
