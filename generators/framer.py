from .base import pick_colors, pick_font_pair, derive_tagline, humanise_type, infer_services


def generate_framer(business):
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

    components = _build_components(types)
    cms_collections = _build_cms(types)
    hours_str = "\n".join(f"  {h}" for h in hours) if hours else "  Contact us for hours"
    review_lines = _format_reviews(reviews)
    services_md = _format_services(services)
    animations = _suggest_animations(types)

    return f"""# Framer Site Setup — {name}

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

## Why Framer?

Framer is perfect for businesses that want a premium, design-led website with smooth animations
and pixel-perfect layouts — no code required, but fully customisable with code if needed.
Ideal for: agencies, creative studios, hospitality, beauty, and premium service businesses.

---

## Site Architecture

```
{name}
├── / (Home)       → Hero, About snippet, Services, Testimonials, CTA
├── /about         → Full brand story, team, values
├── /services      → All services with detail cards
├── /contact       → Form, map, hours, social links
└── /blog (opt.)   → CMS-powered articles
```

---

## Framer Components to Build

{components}

---

## CMS Collections

{cms_collections}

---

## Page Content

### Home Page

  **Hero Section**
  - Title: "{name}"
  - Subtitle: "{description[:120] if description else tagline}"
  - CTA: Primary button "Book Now" | Secondary button "Learn More"
  - Visual: Full-bleed image or video background with overlay

  **About Snippet**
  - Heading: "Why {name}?"
  - Text: "{description if description else f'We are a trusted {biz_type.lower()} dedicated to exceeding your expectations.'}"
  - Link: "Read Our Story →" → /about

  **Services Section**
{services_md}

  **Testimonials Section**
{review_lines}

  **CTA Banner**
  - Heading: "{tagline}"
  - Button: "Get In Touch" → /contact

---

### About Page

  **Brand Story Section**
  - How {name} was founded
  - What makes you different
  - Your commitment to customers

  **Values Section (3 cards)**
  - Quality: We only deliver our best
  - Care: Every customer matters
  - Community: Proudly serving {address.split(",")[0] if address else "our community"}

  **Team Section** (if applicable)
  - Photos, names, and roles of team members

---

### Contact Page

  **Contact Details**
  - Address: {address or "Add your address"}
  - Phone: {phone or "Add your phone"}

  **Opening Hours**
{hours_str}

  **Contact Form**
  - Name, Email, Phone (optional), Message
  - Connect to Framer Forms (built-in) or Formspree

  **Map Section**
  - Embed Google Maps iframe

---

## Animations to Apply

{animations}

---

## Framer-Specific Setup Steps

### 1. Create a New Framer Site
  - Go to **framer.com** → New Project
  - Start from blank canvas or choose a template

### 2. Set Design Tokens
  - Open **Tokens panel** and add:
    - `--color-primary`: {primary}
    - `--color-accent`: {accent}
    - `--font-heading`: {heading_font}
    - `--font-body`: {body_font}

### 3. Add Google Fonts
  - Site Settings → Fonts → Add Custom Font
  - Search for: {heading_font}, {body_font}

### 4. CMS Setup
  - Go to **CMS** tab → Create collections as listed above
  - Connect CMS to dynamic sections on each page

### 5. Forms
  - Use Framer's built-in form component
  - Connect submissions to your email or a CRM

### 6. SEO Settings
  - Page Settings → SEO → set Title and Meta Description per page
  - **Title**: {name} | {biz_type}
  - **Meta**: {tagline} — {biz_type} in {address.split(",")[0] if address else "your city"}.

### 7. Plugins to Install
  | Plugin | Purpose |
  |--------|---------|
  | Framer Analytics | Built-in traffic and conversion tracking |
  | Lottie | Micro-animations for icons and illustrations |
  | Spline | 3D elements for a premium feel |
  | Formspree | Advanced form handling and notifications |

---

## Publishing Checklist

  - [ ] Preview on mobile and tablet breakpoints
  - [ ] Check all animations at reduced motion settings
  - [ ] Add favicon (Site Settings → Favicon)
  - [ ] Set Open Graph image (1200×630px branded banner)
  - [ ] Enable SSL (automatic on Framer)
  - [ ] Connect custom domain (Site Settings → Publish → Custom Domain)

---

## Next Steps

  1. Go to **framer.com** and sign in / create an account
  2. Click **New Project** and start from blank or a template
  3. Set design tokens (colours and fonts) in the Tokens panel
  4. Build the Hero component first — it sets the tone for the whole site
  5. Create CMS collections and populate with sample content
  6. Build remaining pages using the content above
  7. Test on all screen sizes using the responsive preview
  8. Publish to a .framer.website subdomain to share for feedback
  9. Connect your custom domain and go live

  ↗ Open Framer: https://www.framer.com
"""


def _build_components(types):
    combined = " ".join(types).lower()

    base = [
        "  **Navbar** — Logo left, links right, sticky on scroll with background blur",
        "  **Hero** — Full-height section with heading, subheading, dual CTA buttons",
        "  **Feature Card** — Icon, heading, short text (reusable in a 3-column grid)",
        "  **Service Card** — Image, title, description, link arrow (for Services page)",
        "  **Testimonial Card** — Quote, author name, star rating, optional photo",
        "  **CTA Banner** — Full-width coloured section with heading and button",
        "  **Footer** — Logo, navigation links, social icons, copyright",
    ]

    if "restaurant" in combined or "cafe" in combined:
        base.insert(3, "  **Menu Item** — Dish name, description, price, dietary badges")
    elif "hotel" in combined:
        base.insert(3, "  **Room Card** — Photo carousel, room name, price/night, book button")
    elif "gym" in combined or "fitness" in combined:
        base.insert(3, "  **Class Card** — Class name, time, trainer, difficulty badge, book button")
    elif "clothing" in combined or "shoe" in combined:
        base.insert(3, "  **Product Card** — Product photo, name, price, add-to-cart button")

    return "\n".join(base)


def _build_cms(types):
    combined = " ".join(types).lower()

    collections = [
        "  **Services**\n  Fields: Name (text), Description (rich text), Icon (image), Price (text)",
        "  **Testimonials**\n  Fields: Quote (text), Author (text), Rating (number), Photo (image)",
        "  **Team Members**\n  Fields: Name (text), Role (text), Bio (rich text), Photo (image)",
    ]

    if "restaurant" in combined or "cafe" in combined:
        collections.insert(0, "  **Menu Items**\n  Fields: Name, Description, Price, Category, Dietary Tags, Photo")
    elif "hotel" in combined:
        collections.insert(0, "  **Rooms**\n  Fields: Name, Description, Price/Night, Capacity, Amenities, Photos")
    elif "blog" in combined or "news" in combined:
        collections.insert(0, "  **Blog Posts**\n  Fields: Title, Slug, Author, Date, Category, Body, Cover Image")

    collections.append("  **FAQs**\n  Fields: Question (text), Answer (rich text), Category (text)")

    return "\n\n".join(collections)


def _suggest_animations(types):
    combined = " ".join(types).lower()

    base = [
        "  **Fade In Up** — Apply to headings and paragraphs as they enter the viewport (delay: 0.1s, duration: 0.5s)",
        "  **Scale In** — Apply to cards and images (scale from 0.95 → 1, opacity 0 → 1)",
        "  **Stagger Children** — For grid cards and list items, stagger delay by 0.1s per item",
        "  **Hover Lift** — Cards rise 4px with shadow on hover (transform: translateY(-4px))",
        "  **Smooth Scroll** — Enable smooth scroll in Site Settings for anchor navigation",
    ]

    if "spa" in combined or "hotel" in combined or "luxury" in combined:
        base.insert(0, "  **Parallax Hero** — Slow parallax scroll on hero background image for a premium feel")
    elif "gym" in combined or "fitness" in combined:
        base.insert(0, "  **Bold Entrance** — Hero heading slides in from left at 0.6s for high energy feel")

    return "\n".join(base)


def _format_services(services):
    lines = ""
    for service_name, desc in services:
        lines += f"    - **{service_name}**: {desc}\n"
    return lines


def _format_reviews(reviews):
    if not reviews:
        return "  Add customer testimonials after launch."
    lines = ""
    for r in reviews[:3]:
        excerpt = r["text"][:120].strip()
        if excerpt:
            lines += f'  > "{excerpt}..." — **{r["author"]}**, {r["rating"]}★\n\n'
    return lines or "  Add customer testimonials."
