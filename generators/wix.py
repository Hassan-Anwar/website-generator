from .base import pick_colors, pick_font_pair, derive_tagline, humanise_type, infer_services


def generate_wix(business):
    name = business.get("name", "Your Business")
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
    services = infer_services(business)

    template = _pick_template(types)
    hours_str = "\n".join(f"  {h}" for h in hours) if hours else "  Contact us for hours"
    services_md = _format_services(services)
    review_lines = _format_reviews(reviews)
    apps_md = _recommend_wix_apps(types)
    pages = _recommend_pages(types)

    return f"""# Wix Website Setup — {name}

---

## Site Identity

| Field | Value |
|-------|-------|
| **Site Name** | {name} |
| **Tagline** | {tagline} |
| **Business Type** | {biz_type} |
| **Primary Colour** | {primary} |
| **Accent Colour** | {accent} |
| **Heading Font** | {heading_font} |
| **Body Font** | {body_font} |
| **Rating** | {rating}★ ({review_count} reviews) |

---

## Recommended Wix Template

**{template[0]}** — {template[1]}

Category: {template[2]}

To find it: Go to **wix.com/website-template** → search "{template[0]}"

---

## Page Structure

{pages}

---

## Home Page Content

  **Hero Strip**
  - Title: "Welcome to {name}"
  - Subtitle: "{description[:100] if description else tagline}"
  - Button: "Book Now" or "Contact Us"
  - Background: Add a high-quality photo of your business

  **About Strip**
  - Heading: "About {name}"
  - Text: {description if description else f"We are a trusted {biz_type.lower()} serving our community with passion and expertise."}

  **Features Strip (3 columns)**
  - Column 1: Icon + "Quality" + short benefit text
  - Column 2: Icon + "Experience" + short benefit text
  - Column 3: Icon + "Customer Care" + short benefit text

  **Testimonials Strip**
{review_lines}

  **Contact/CTA Strip**
  - Heading: "Ready to Get Started?"
  - Button: "Book Now" linking to Contact page

---

## Services Section

{services_md}

---

## Contact Details

  - **Address**: {address or "Add your address"}
  - **Phone**: {phone or "Add your phone number"}

  **Opening Hours**:
{hours_str}

---

## Wix Apps to Add

{apps_md}

---

## SEO Settings (Settings → SEO Basics)

  - **Site Title**: {name} | {biz_type} | {address.split(",")[0] if address else "Your City"}
  - **Meta Description**: {tagline} — {biz_type} offering quality services. Contact us today.
  - **Enable Wix SEO Wiz** for guided optimisation

---

## Next Steps

  1. Go to **wix.com** and create a free account
  2. Search for the **{template[0]}** template and click "Edit"
  3. In the Wix Editor, update each strip with the content above
  4. Go to **Settings → Business Info** and add your address, phone, and hours
  5. In **Apps** → install the apps listed above
  6. Connect your domain in **Settings → Domains**
  7. Click **Publish** when ready

  ↗ Start on Wix: https://www.wix.com/create/website
"""


def _pick_template(types):
    combined = " ".join(types).lower()

    if "hair" in combined or "beauty" in combined or "spa" in combined:
        return ("Glamour Beauty", "Elegant layout ideal for salons and beauty studios", "Beauty & Wellness")
    if "restaurant" in combined or "cafe" in combined:
        return ("Bon Appétit", "Food-forward design with a strong visual menu section", "Restaurants & Food")
    if "gym" in combined or "fitness" in combined:
        return ("FitLife", "Bold, energetic layout for fitness studios and gyms", "Sports & Fitness")
    if "hotel" in combined or "accommodation" in combined:
        return ("Boutique Hotel", "Sophisticated design for hospitality businesses", "Hotels & Accommodation")
    if "dentist" in combined or "doctor" in combined or "health" in combined:
        return ("MedCare", "Clean, professional design for healthcare providers", "Health & Medical")
    if "law" in combined or "accounting" in combined or "finance" in combined:
        return ("Corporate Pro", "Trustworthy, professional layout for B2B services", "Business Services")
    if "real_estate" in combined:
        return ("Property Hub", "Property showcase with listings and search", "Real Estate")

    return ("Business Pro", "Clean, versatile template suitable for any service business", "Business")


def _format_services(services):
    lines = ""
    for service_name, desc in services:
        lines += f"  **{service_name}**\n  {desc}\n\n"
    return lines


def _format_reviews(reviews):
    if not reviews:
        return "  No reviews available — add your own testimonials."

    lines = ""
    for r in reviews[:3]:
        excerpt = r["text"][:120].strip()
        if excerpt:
            lines += f'  > "{excerpt}..." — **{r["author"]}**, {r["rating"]}★\n\n'
    return lines or "  Add your own customer testimonials."


def _recommend_wix_apps(types):
    combined = " ".join(types).lower()

    apps = [
        ("**Wix Bookings**", "Let customers book appointments online", "Free / Premium plans"),
        ("**Wix Chat**", "Live chat widget for instant customer support", "Free"),
        ("**Wix Forms**", "Contact forms and lead capture", "Free"),
        ("**Wix Inbox**", "Unified messaging from all channels", "Free"),
    ]

    if "restaurant" in combined or "cafe" in combined:
        apps.insert(0, ("**Wix Restaurants**", "Full online ordering and menu management", "Free + transaction fees"))
    elif "hotel" in combined:
        apps.insert(0, ("**Wix Hotels**", "Room listings, availability calendar, and bookings", "Premium"))
    elif "fitness" in combined or "gym" in combined:
        apps.insert(0, ("**Wix Fitness**", "Class schedules, memberships, and video on demand", "Premium"))

    apps.append(("**Wix SEO Wiz**", "Step-by-step SEO guidance and keyword suggestions", "Free"))
    apps.append(("**Wix Email Marketing**", "Send newsletters and promotions to subscribers", "Free tier"))

    return "\n".join(f"  - {a[0]}: {a[1]} — *{a[2]}*" for a in apps)


def _recommend_pages(types):
    combined = " ".join(types).lower()

    base_pages = ["Home", "About", "Services", "Contact"]

    if "restaurant" in combined or "cafe" in combined:
        base_pages = ["Home", "Menu", "About", "Gallery", "Reservations", "Contact"]
    elif "hotel" in combined:
        base_pages = ["Home", "Rooms", "About", "Gallery", "Amenities", "Contact"]
    elif "gym" in combined or "fitness" in combined:
        base_pages = ["Home", "Classes", "Membership", "About", "Trainers", "Contact"]
    elif "dentist" in combined or "doctor" in combined:
        base_pages = ["Home", "Services", "About Us", "Team", "Patient Info", "Contact"]

    return "\n".join(f"  - **{p}**" for p in base_pages)
