from .base import pick_colors, pick_font_pair, derive_tagline, humanise_type, infer_services


def generate_webflow(business):
    name = business.get("name", "Your Business")
    address = business.get("address", "")
    phone = business.get("phone", "")
    website = business.get("website", "")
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

    home_copy = _write_home(business, tagline)
    about_copy = _write_about(business)
    services_md = _write_services(services)
    contact_md = _write_contact(business)
    hours_str = "\n".join(f"  {h}" for h in hours) if hours else "  Contact us for hours"

    review_lines = ""
    for r in reviews[:3]:
        excerpt = r["text"][:120].strip()
        if excerpt:
            review_lines += f'  > "{excerpt}..." — **{r["author"]}**, {r["rating"]}★\n\n'

    return f"""# Webflow Site Setup — {name}

---

## Project Identity

| Field | Value |
|-------|-------|
| **Site Name** | {name} |
| **Tagline** | {tagline} |
| **Business Type** | {biz_type} |
| **Primary Colour** | {primary} |
| **Accent Colour** | {accent} |
| **Heading Font** | {heading_font} (add via Webflow Font Manager) |
| **Body Font** | {body_font} (add via Webflow Font Manager) |
| **Rating** | {rating}★ ({review_count} reviews) |

---

## Site Architecture

```
{name}
├── Home         → Hero, Features, Testimonials, CTA
├── About        → Story, Mission, Team
├── Services     → Service cards with descriptions
├── Contact      → Form, Map, Hours, Details
└── Blog (opt.)  → CMS collection for articles/news
```

---

## Page Content

### Home Page

{home_copy}

---

### About Page

{about_copy}

---

### Services Page

{services_md}

---

### Contact Page

{contact_md}

---

## Testimonials Section

{review_lines or "  Add your own customer testimonials after launch."}

---

## Webflow-Specific Setup Steps

### 1. Create a New Project
  - Go to **webflow.com** → New Project
  - Choose a template or start blank
  - Name it: **{name}**

### 2. Global Styles (Style Guide Page)
  - **H1**: {heading_font}, 56px, weight 700, colour {primary}
  - **H2**: {heading_font}, 40px, weight 600, colour {primary}
  - **H3**: {heading_font}, 28px, weight 500
  - **Body**: {body_font}, 16px, line-height 1.6, colour #374151
  - **Buttons (Primary)**: background {primary}, white text, 4px radius
  - **Buttons (Secondary)**: border {primary}, {primary} text, transparent bg

### 3. Create Pages
  - Add pages: Home, About, Services, Contact
  - Use the content above for each page's copy

### 4. Add CMS Collections (optional)
  - **Services** collection: Name, Description, Icon, Price
  - **Testimonials** collection: Quote, Author, Rating, Photo
  - **Team** collection: Name, Role, Bio, Photo

### 5. Recommended Webflow Apps & Integrations
  | Tool | Purpose |
  |------|---------|
  | Finsweet Client-First | CSS class naming convention |
  | Memberstack | Member login / gated content |
  | Jetboost | Search, filtering, and favourites |
  | Zapier | Connect forms to email / CRM |
  | Loom | Embed video walkthroughs |

### 6. SEO Settings (per page)
  - **Title**: {name} — [Page Name]
  - **Meta Description**: {tagline} — {biz_type} in {address.split(",")[0] if address else "your city"}.
  - **OG Image**: Upload a branded banner image (1200×630px)

### 7. Form Setup
  - Connect contact form to email: your@email.com
  - Enable spam protection (Webflow built-in reCAPTCHA)
  - Add a thank-you redirect after submission

---

## Publishing Checklist

- [ ] Add favicon and browser tab title
- [ ] Set canonical URLs for all pages
- [ ] Test on mobile, tablet, and desktop
- [ ] Enable SSL (automatic on Webflow)
- [ ] Connect custom domain in **Project Settings → Hosting**
- [ ] Submit sitemap to Google Search Console

---

## Next Steps

  1. Open **webflow.com** and sign in / create an account
  2. Create a new project named "{name}"
  3. Set fonts in **Project Settings → Fonts** → add Google Fonts: {heading_font}, {body_font}
  4. Set CSS variables in **Style Panel** with the colours above
  5. Build pages using the content provided
  6. Publish to a .webflow.io subdomain to test
  7. When ready, connect your custom domain

  ↗ Open Webflow Designer: https://webflow.com/dashboard
"""


def _write_home(business, tagline):
    name = business.get("name", "Our Business")
    description = business.get("description", "")
    types = business.get("types", [])
    biz_type = humanise_type(types)

    headline = f"Welcome to {name}"
    subheadline = description if description else f"Your trusted {biz_type.lower()} — delivering quality and care."
    features = _derive_features(business)

    features_md = "\n".join(f"  - **{f[0]}**: {f[1]}" for f in features)

    return f"""  **Hero Section**
  - Headline: "{headline}"
  - Subheadline: "{subheadline[:100]}"
  - CTA Button: "Book Now" / "Get Started" / "Shop Now"
  - Background: Full-width image or gradient using {business.get('_primary', '#2563EB')}

  **Feature Strip (3 columns)**
{features_md}

  **Tagline Banner**
  - Text: "{tagline}"
  - Style: Full-width coloured band

  **Social Proof Bar**
  - Show rating and review count from Google
  - Include "As featured in" logos if applicable"""


def _write_about(business):
    name = business.get("name", "Our Business")
    description = business.get("description", "")
    reviews = business.get("reviews", [])
    types = business.get("types", [])
    biz_type = humanise_type(types)
    address = business.get("address", "")
    city = address.split(",")[0] if address else "our city"

    para1 = description if description else (
        f"{name} has been proudly serving {city} with exceptional {biz_type.lower()} services. "
        f"We believe in quality, care, and going above and beyond for every customer."
    )

    para2 = (
        f"Our team is passionate about what we do, and it shows in every interaction. "
        f"From the moment you walk through our doors (or visit us online), "
        f"you'll feel the difference that genuine expertise and dedication makes."
    )

    return f"""  **Para 1 — Who We Are**
  "{para1}"

  **Para 2 — Our Mission**
  "{para2}"

  **Values Section (3 items)**
  - Quality First — We never compromise on standards
  - Customer Care — Your satisfaction is our measure of success
  - Community — Proudly serving {city} and beyond"""


def _write_services(services):
    lines = "  **Service Cards:**\n\n"
    for service_name, desc in services:
        lines += f"  **{service_name}**\n  {desc}\n\n"
    return lines


def _write_contact(business):
    address = business.get("address", "Not provided")
    phone = business.get("phone", "Not provided")
    hours = business.get("hours", [])

    hours_str = "\n".join(f"  | {h.split(': ')[0]} | {h.split(': ')[1] if ': ' in h else h} |" for h in hours)

    return f"""  **Contact Details Block**
  - Address: {address}
  - Phone: {phone}
  - Email: [Add your email here]

  **Opening Hours Table**

  | Day | Hours |
  |-----|-------|
{hours_str or "  | Contact us for hours | — |"}

  **Map Embed**
  - Use Google Maps embed code
  - Search: "{address}" on maps.google.com → Share → Embed map

  **Contact Form Fields**
  - Name (required)
  - Email (required)
  - Phone (optional)
  - Message (required)
  - Submit: "Send Message" """


def _derive_features(business):
    types = business.get("types", [])
    combined = " ".join(types).lower()

    if "hair" in combined or "beauty" in combined:
        return [
            ("Expert Team", "Skilled professionals dedicated to your needs"),
            ("Premium Products", "Only the finest brands and ingredients"),
            ("Easy Booking", "Book online or call — we're here for you"),
        ]
    if "restaurant" in combined or "cafe" in combined:
        return [
            ("Fresh Ingredients", "Locally sourced, seasonal produce every day"),
            ("Welcoming Atmosphere", "A place to relax, connect, and enjoy"),
            ("Exceptional Service", "Attentive staff who care about your experience"),
        ]
    if "gym" in combined or "fitness" in combined:
        return [
            ("Modern Equipment", "State-of-the-art machines and free weights"),
            ("Expert Trainers", "Certified coaches to guide your journey"),
            ("Flexible Hours", "Open early and late to fit your schedule"),
        ]

    return [
        ("Quality Service", "We hold ourselves to the highest standards"),
        ("Expert Team", "Experienced professionals at your service"),
        ("Customer First", "Your satisfaction is our top priority"),
    ]
