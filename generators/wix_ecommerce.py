from .base import pick_colors, pick_font_pair, derive_tagline, humanise_type


def generate_wix_ecommerce(business):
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

    catalogue = _build_catalogue(types)
    payment_methods = _recommend_payments(types)
    shipping = _build_shipping(types)
    apps_md = _recommend_apps(types)
    review_lines = _format_reviews(reviews)
    hours_str = "\n".join(f"  {h}" for h in hours) if hours else "  Contact us for hours"

    return f"""# Wix eCommerce Store Setup — {name}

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

## Why Wix eCommerce?

Wix Stores is ideal for small-to-medium businesses that want an all-in-one platform:
no coding required, beautiful templates, and built-in payments, inventory, and shipping.

---

## Store Structure

### Navigation
  - Home
  - Shop (linked to product catalogue)
  - Collections
  - About
  - Contact
  - Cart / Checkout (auto-generated)

---

## Product Catalogue

{_format_catalogue(catalogue)}

---

## Payment Methods

{payment_methods}

---

## Shipping & Delivery Setup

{shipping}

---

## Home Page Content

  **Hero Strip**
  - Heading: "Shop {name}"
  - Subheading: "{description[:100] if description else tagline}"
  - Button: "Shop Now" → links to /shop
  - Background: Lifestyle photo of your products

  **Featured Collections Strip**
  - Show 3 featured product collections with images
  - Use the collection names from the Product Catalogue above

  **Trust Badges Strip**
  - Free Shipping (if applicable)
  - Secure Checkout
  - Easy Returns
  - 5-Star Reviews

  **Testimonials Strip**
{review_lines}

  **Newsletter Strip**
  - Heading: "Join Our Community"
  - Incentive: "Get 10% off your first order"
  - Email capture field

---

## Wix Stores Apps

{apps_md}

---

## Store Policies to Create

  1. **Shipping Policy** — Estimated delivery times, carriers used, international shipping info
  2. **Return & Refund Policy** — Return window, condition requirements, refund process
  3. **Privacy Policy** — How customer data is used (required for GDPR)
  4. **Terms & Conditions** — General legal terms

  > Tip: Wix has a **Policy Generator** in Store Settings → Policies

---

## SEO & Marketing

  - **Store Title**: {name} | {biz_type} | Free Shipping Available
  - **Meta Description**: Shop {name} — {tagline} Browse our range of {biz_type.lower()} products online.
  - Enable **Wix SEO Wiz** for guided keyword optimisation
  - Connect **Google Analytics** and **Facebook Pixel** in Marketing Tools

---

## Contact & Business Info

  - **Address**: {address or "Add your address in Wix Dashboard"}
  - **Phone**: {phone or "Add your phone number"}

  **Hours**:
{hours_str}

---

## Next Steps

  1. Go to **wix.com** → Create a new site → Choose "Online Store" category
  2. Pick a template — search "ecommerce" or your business type
  3. In the Wix Editor, go to **Add Apps** → install **Wix Stores** (if not pre-installed)
  4. In **Wix Stores → Products**, add your products with photos, prices, and variants
  5. In **Wix Stores → Settings → Payments**, connect your payment method
  6. In **Wix Stores → Settings → Shipping**, configure shipping rules
  7. Create Store Policies using the Wix Policy Generator
  8. Install additional apps from the list above
  9. Test checkout with a real payment before going live
  10. Publish and connect your domain

  ↗ Start Wix Store: https://www.wix.com/create/website/ecommerce
"""


def _build_catalogue(types):
    combined = " ".join(types).lower()

    if "clothing" in combined:
        return [
            ("Women's", ["Tops", "Dresses", "Bottoms", "Jackets", "Activewear"]),
            ("Men's", ["Shirts", "Trousers", "Jackets", "T-Shirts"]),
            ("Accessories", ["Bags", "Jewellery", "Scarves", "Hats"]),
            ("Sale", ["Discounted items — limited stock"]),
        ]
    if "jewelry" in combined:
        return [
            ("Necklaces", ["Pendants", "Chains", "Statement Pieces"]),
            ("Rings", ["Fashion Rings", "Engagement", "Stackable"]),
            ("Earrings", ["Studs", "Hoops", "Drop Earrings"]),
            ("Gift Sets", ["For Her", "For Him", "Occasions"]),
        ]
    if "food" in combined or "grocery" in combined:
        return [
            ("Fresh Produce", ["Fruits", "Vegetables", "Herbs"]),
            ("Pantry", ["Oils", "Sauces", "Grains", "Baking"]),
            ("Drinks", ["Coffee", "Tea", "Juices", "Soft Drinks"]),
            ("Snacks", ["Nuts", "Chocolate", "Healthy Snacks"]),
        ]
    if "florist" in combined:
        return [
            ("Bouquets", ["Classic Roses", "Mixed Seasonal", "Wildflower"]),
            ("Arrangements", ["Table Centrepieces", "Vase Arrangements"]),
            ("Occasions", ["Weddings", "Funerals", "Birthdays", "Corporate"]),
            ("Plants", ["Indoor Plants", "Succulents", "Potted Flowers"]),
        ]
    if "home_goods" in combined or "furniture" in combined:
        return [
            ("Living Room", ["Sofas", "Coffee Tables", "Rugs", "Lighting"]),
            ("Bedroom", ["Beds", "Wardrobes", "Bedding", "Mirrors"]),
            ("Kitchen", ["Dining Tables", "Storage", "Kitchen Accessories"]),
            ("Decor", ["Art Prints", "Candles", "Cushions", "Vases"]),
        ]
    if "pet" in combined:
        return [
            ("Dogs", ["Food", "Toys", "Beds", "Collars & Leads"]),
            ("Cats", ["Food", "Toys", "Scratching Posts", "Beds"]),
            ("Small Pets", ["Food", "Cages", "Accessories"]),
            ("Grooming", ["Shampoos", "Brushes", "Trimmers"]),
        ]

    return [
        ("Featured Products", ["Bestsellers", "New Arrivals"]),
        ("All Products", ["Browse everything"]),
        ("Special Offers", ["Deals and promotions"]),
    ]


def _format_catalogue(catalogue):
    lines = ""
    for collection, items in catalogue:
        lines += f"  **{collection}**\n"
        for item in items:
            lines += f"    • {item}\n"
        lines += "\n"
    return lines


def _recommend_payments(types):
    return """  **Wix Payments** (built-in — recommended)
  - Accepts: Visa, Mastercard, Amex, Apple Pay, Google Pay
  - No monthly fees; transaction fee applies
  - Instant setup, funds paid to your bank account

  **PayPal**
  - Great for customers who prefer not to enter card details
  - Enable in Wix Stores → Settings → Payments → Add PayPal

  **Stripe** (via Wix Payments in supported regions)
  - Industry-leading payment security

  **Buy Now Pay Later**
  - Consider Klarna or Afterpay for higher-value items
  - Available as add-on apps in Wix App Market"""


def _build_shipping(types):
    return """  **Domestic Shipping**
  - Standard (3–5 business days): £3.99 / Free over £50
  - Express (1–2 business days): £7.99
  - Set up in: Wix Stores → Settings → Shipping & Fulfillment

  **Local Pickup**
  - Offer free in-store pickup if you have a physical location
  - Enable in: Wix Stores → Settings → Pickup

  **International Shipping**
  - Set separate rates by region in Shipping Settings
  - Consider a flat rate (e.g. £12.99 to EU, £19.99 worldwide)

  **Fulfilment Options**
  - Self-fulfilment: pack and ship yourself
  - Third-party: integrate with ShipBob or Royal Mail Click & Drop"""


def _recommend_apps(types):
    combined = " ".join(types).lower()

    apps = [
        ("**Wix Product Reviews**", "Let customers leave star ratings and photo reviews", "Free"),
        ("**Wix Email Marketing**", "Send abandoned cart emails and promotions", "Free tier"),
        ("**Wix Chat**", "Live chat for pre-purchase questions", "Free"),
        ("**Wix Loyalty Points**", "Reward repeat customers with a points program", "Free"),
    ]

    if "clothing" in combined:
        apps.insert(0, ("**Modalyst**", "Dropshipping supplier integration", "Free / $35/mo"))
    elif "food" in combined:
        apps.insert(0, ("**Wix Restaurants**", "Online ordering and delivery management", "Free + fees"))

    apps.append(("**Google Shopping**", "Sync products with Google Shopping listings", "Free"))
    apps.append(("**Facebook & Instagram**", "Sell directly on social platforms", "Free"))

    return "\n".join(f"  - {a[0]}: {a[1]} — *{a[2]}*" for a in apps)


def _format_reviews(reviews):
    if not reviews:
        return "  Add your own customer testimonials after your first sales."
    lines = ""
    for r in reviews[:3]:
        excerpt = r["text"][:120].strip()
        if excerpt:
            lines += f'  > "{excerpt}..." — **{r["author"]}**, {r["rating"]}★\n\n'
    return lines or "  Add your own customer testimonials."
