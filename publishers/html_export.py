"""
HTML Export publisher — generates a complete, self-contained multi-page website
as a ZIP archive. Works without any third-party account.
Used for Framer (no API) and as a universal fallback.
"""

import io
import zipfile
import html as html_lib


class HtmlExportPublisher:

    def __init__(self):
        self.errors = []

    def validate(self) -> tuple:
        return True, "HTML export is always available — no credentials needed."

    def publish(self, content: dict) -> dict:
        """Returns {"success": True, "zip_bytes": bytes, "created": [...]}"""
        self.errors = []
        name = content.get("business_name", "My Business")
        primary = content.get("primary_color", "#2563EB")
        accent = content.get("accent_color", "#F0F4FF")
        heading_font = content.get("heading_font", "Poppins")
        body_font = content.get("body_font", "Inter")
        tagline = content.get("tagline", "")
        pages_data = content.get("pages", {})

        css = self._build_css(primary, accent, heading_font, body_font)
        nav_links = [
            ("index.html", "Home"),
            ("about.html", "About"),
            ("services.html", "Services"),
            ("contact.html", "Contact"),
        ]

        pages = {
            "index.html":    self._home_page(content, css, nav_links),
            "about.html":    self._about_page(content, css, nav_links),
            "services.html": self._services_page(content, css, nav_links),
            "contact.html":  self._contact_page(content, css, nav_links),
        }

        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
            for filename, html in pages.items():
                zf.writestr(filename, html)

        created = list(pages.keys())

        return {
            "success": True,
            "zip_bytes": buf.getvalue(),
            "created": created,
            "errors": [],
            "note": (
                "Your website has been generated as a ZIP file containing 4 HTML pages. "
                "Extract the ZIP and open index.html in a browser to preview. "
                "To go live, upload all files to any web host (Netlify, GitHub Pages, etc.)."
            ),
        }

    # ── CSS ───────────────────────────────────────────────────────────────

    def _build_css(self, primary, accent, h_font, b_font) -> str:
        return f"""
@import url('https://fonts.googleapis.com/css2?family={h_font.replace(' ', '+')}:wght@400;600;700&family={b_font.replace(' ', '+')}:wght@400;500&display=swap');

*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

:root {{
  --primary: {primary};
  --accent: {accent};
  --text: #1a1a2e;
  --muted: #6b7280;
  --white: #ffffff;
  --radius: 12px;
  --font-h: '{h_font}', sans-serif;
  --font-b: '{b_font}', sans-serif;
}}

body {{
  font-family: var(--font-b);
  color: var(--text);
  line-height: 1.7;
  background: var(--white);
}}

/* Nav */
nav {{
  position: sticky; top: 0; z-index: 100;
  background: rgba(255,255,255,0.95);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid #e5e7eb;
  padding: 0 5%;
  display: flex; align-items: center; justify-content: space-between;
  height: 68px;
}}
.nav-logo {{
  font-family: var(--font-h);
  font-size: 1.25rem; font-weight: 700;
  color: var(--primary); text-decoration: none;
}}
.nav-links {{ display: flex; gap: 32px; list-style: none; }}
.nav-links a {{ color: var(--text); text-decoration: none; font-size: 0.9rem; font-weight: 500; transition: color 0.2s; }}
.nav-links a:hover {{ color: var(--primary); }}

/* Hero */
.hero {{
  background: linear-gradient(135deg, var(--primary) 0%, color-mix(in srgb, var(--primary) 70%, black) 100%);
  color: white;
  padding: 120px 5% 100px;
  text-align: center;
}}
.hero h1 {{
  font-family: var(--font-h);
  font-size: clamp(2.2rem, 5vw, 4rem);
  font-weight: 700; line-height: 1.15;
  margin-bottom: 20px;
}}
.hero p {{
  font-size: clamp(1rem, 2vw, 1.25rem);
  opacity: 0.9; max-width: 600px; margin: 0 auto 36px;
}}
.btn {{
  display: inline-block;
  padding: 14px 32px;
  border-radius: var(--radius);
  font-weight: 600; font-size: 1rem;
  text-decoration: none; cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
  border: none;
}}
.btn:hover {{ transform: translateY(-2px); box-shadow: 0 8px 24px rgba(0,0,0,0.2); }}
.btn-white {{ background: white; color: var(--primary); }}
.btn-outline {{ background: transparent; color: white; border: 2px solid white; margin-left: 12px; }}

/* Sections */
section {{ padding: 80px 5%; }}
section.alt {{ background: var(--accent); }}
.section-title {{
  font-family: var(--font-h);
  font-size: clamp(1.6rem, 3vw, 2.4rem);
  font-weight: 700; text-align: center;
  margin-bottom: 12px; color: var(--text);
}}
.section-sub {{
  text-align: center; color: var(--muted);
  max-width: 560px; margin: 0 auto 52px; font-size: 1.05rem;
}}

/* Grid cards */
.grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 24px; }}
.card {{
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: var(--radius);
  padding: 28px 24px;
  transition: transform 0.2s, box-shadow 0.2s;
}}
.card:hover {{ transform: translateY(-4px); box-shadow: 0 12px 32px rgba(0,0,0,0.08); }}
.card h3 {{ font-family: var(--font-h); font-size: 1.1rem; font-weight: 600; margin-bottom: 8px; color: var(--text); }}
.card p {{ color: var(--muted); font-size: 0.92rem; line-height: 1.6; }}
.card .price {{ display: inline-block; margin-top: 12px; font-weight: 600; color: var(--primary); font-size: 0.9rem; }}

/* About */
.about-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 60px; align-items: center; }}
.about-text h2 {{ font-family: var(--font-h); font-size: 2rem; font-weight: 700; margin-bottom: 20px; }}
.about-text p {{ color: var(--muted); margin-bottom: 16px; }}
.about-img {{
  background: linear-gradient(135deg, color-mix(in srgb, var(--primary) 20%, white), var(--accent));
  border-radius: var(--radius); height: 380px;
  display: flex; align-items: center; justify-content: center;
  font-size: 80px;
}}
.values-list {{ list-style: none; margin-top: 24px; }}
.values-list li {{ padding: 10px 0; border-bottom: 1px solid #e5e7eb; font-size: 0.95rem; }}
.values-list li strong {{ color: var(--primary); }}

/* Contact form */
.contact-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 60px; }}
.contact-info h2 {{ font-family: var(--font-h); font-size: 1.8rem; font-weight: 700; margin-bottom: 16px; }}
.contact-info p {{ color: var(--muted); margin-bottom: 24px; }}
.contact-detail {{ display: flex; align-items: flex-start; gap: 12px; margin-bottom: 16px; color: var(--muted); font-size: 0.95rem; }}
.contact-detail .icon {{ font-size: 1.2rem; }}
form {{ display: flex; flex-direction: column; gap: 14px; }}
form input, form textarea {{
  padding: 12px 16px;
  border: 1px solid #e5e7eb; border-radius: var(--radius-sm, 8px);
  font-family: var(--font-b); font-size: 0.95rem;
  outline: none; transition: border-color 0.2s;
  width: 100%;
}}
form input:focus, form textarea:focus {{ border-color: var(--primary); }}
form textarea {{ resize: vertical; min-height: 120px; }}
form button {{ align-self: flex-start; }}

/* CTA */
.cta-section {{
  background: var(--primary); color: white; text-align: center; padding: 80px 5%;
}}
.cta-section h2 {{ font-family: var(--font-h); font-size: 2rem; font-weight: 700; margin-bottom: 12px; }}
.cta-section p {{ opacity: 0.85; margin-bottom: 32px; font-size: 1.05rem; }}

/* Footer */
footer {{
  background: #0f172a; color: #94a3b8;
  padding: 40px 5%; text-align: center; font-size: 0.875rem;
}}
footer a {{ color: #94a3b8; text-decoration: none; }}
footer a:hover {{ color: white; }}

/* Responsive */
@media (max-width: 768px) {{
  nav {{ padding: 0 4%; }}
  .nav-links {{ display: none; }}
  .hero {{ padding: 80px 5% 60px; }}
  .about-grid, .contact-grid {{ grid-template-columns: 1fr; gap: 32px; }}
  .about-img {{ height: 240px; }}
  section {{ padding: 60px 5%; }}
}}
"""

    # ── Page builders ─────────────────────────────────────────────────────

    def _wrap(self, title, css, nav_links, body_html, content) -> str:
        name = html_lib.escape(content.get("business_name", "My Business"))
        nav_html = "\n".join(
            f'<li><a href="{href}">{label}</a></li>'
            for href, label in nav_links
        )
        meta_desc = html_lib.escape(content.get("meta_description", ""))
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="description" content="{meta_desc}" />
  <title>{html_lib.escape(title)}</title>
  <style>{css}</style>
</head>
<body>
  <nav>
    <a class="nav-logo" href="index.html">{name}</a>
    <ul class="nav-links">{nav_html}</ul>
  </nav>
  {body_html}
  <footer>
    <p>&copy; 2025 {name}. All rights reserved.</p>
  </footer>
</body>
</html>"""

    def _home_page(self, c, css, nav) -> str:
        name = html_lib.escape(c.get("business_name", "My Business"))
        tagline = html_lib.escape(c.get("tagline", ""))
        home = c.get("pages", {}).get("home", {})
        headline = html_lib.escape(home.get("hero_headline", f"Welcome to {name}"))
        sub = html_lib.escape(home.get("hero_subheadline", tagline))
        cta = html_lib.escape(home.get("cta_text", "Get Started"))
        features = home.get("features", [])
        about_snippet = html_lib.escape(home.get("about_snippet", ""))

        feat_cards = "".join(
            f"<div class='card'><h3>{html_lib.escape(f['title'])}</h3><p>{html_lib.escape(f['body'])}</p></div>"
            for f in features
        )
        about_sec = (
            f"<section class='alt'>"
            f"<h2 class='section-title'>Who We Are</h2>"
            f"<p class='section-sub'>{about_snippet}</p>"
            f"</section>"
        ) if about_snippet else ""

        body = f"""
<section class='hero'>
  <h1>{headline}</h1>
  <p>{sub}</p>
  <a href="contact.html" class="btn btn-white">{cta}</a>
  <a href="services.html" class="btn btn-outline">Our Services</a>
</section>
{'<section><h2 class="section-title">Why Choose Us?</h2><div class="grid">' + feat_cards + '</div></section>' if feat_cards else ''}
{about_sec}
<section class="cta-section">
  <h2>Ready to get started?</h2>
  <p>Contact us today and let's build something great together.</p>
  <a href="contact.html" class="btn btn-white">Get in Touch</a>
</section>"""
        return self._wrap(f"{name} — {tagline}", css, nav, body, c)

    def _about_page(self, c, css, nav) -> str:
        name = html_lib.escape(c.get("business_name", "My Business"))
        about = c.get("pages", {}).get("about", {})
        headline = html_lib.escape(about.get("headline", f"About {name}"))
        body_html = about.get("body", f"<p>Welcome to {name}.</p>")
        values = about.get("values", [])
        vals_li = "".join(
            f"<li><strong>{html_lib.escape(v['title'])}</strong> — {html_lib.escape(v['body'])}</li>"
            for v in values
        )
        emoji = self._emoji_for_type(c)
        body = f"""
<section class='hero' style='padding: 80px 5% 60px'>
  <h1>{headline}</h1>
</section>
<section>
  <div class='about-grid'>
    <div class='about-img'>{emoji}</div>
    <div class='about-text'>
      <h2>Our Story</h2>
      {body_html}
      {'<ul class="values-list">' + vals_li + '</ul>' if vals_li else ''}
    </div>
  </div>
</section>"""
        return self._wrap(f"About — {name}", css, nav, body, c)

    def _services_page(self, c, css, nav) -> str:
        name = html_lib.escape(c.get("business_name", "My Business"))
        services = c.get("pages", {}).get("services", [])
        is_ecom = bool(c.get("products"))

        if is_ecom:
            products = c.get("products", [])
            cards = "".join(
                f"<div class='card'>"
                f"<h3>{html_lib.escape(p['title'])}</h3>"
                f"<p>{html_lib.escape(p['description'])}</p>"
                f"{'<span class=price>£' + html_lib.escape(str(p['price'])) + '</span>' if p.get('price') else ''}"
                f"</div>"
                for p in products
            )
            title_text = "Our Products"
        else:
            cards = "".join(
                f"<div class='card'>"
                f"<h3>{html_lib.escape(s['name'])}</h3>"
                f"<p>{html_lib.escape(s['description'])}</p>"
                f"{'<span class=price>' + html_lib.escape(s['price']) + '</span>' if s.get('price') else ''}"
                f"</div>"
                for s in services
            )
            title_text = "Our Services"

        body = f"""
<section class='hero' style='padding: 80px 5% 60px'>
  <h1>{title_text}</h1>
  <p style='max-width:560px;margin:0 auto'>Everything we offer, crafted with care.</p>
</section>
<section>
  <div class='grid'>{cards}</div>
</section>
<section class='cta-section'>
  <h2>Interested? Let's talk.</h2>
  <p>Get in touch and we'll find the right solution for you.</p>
  <a href='contact.html' class='btn btn-white'>Contact Us</a>
</section>"""
        return self._wrap(f"Services — {name}", css, nav, body, c)

    def _contact_page(self, c, css, nav) -> str:
        name = html_lib.escape(c.get("business_name", "My Business"))
        contact = c.get("pages", {}).get("contact", {})
        headline = html_lib.escape(contact.get("headline", f"Contact {name}"))
        body_text = html_lib.escape(contact.get("body", "We'd love to hear from you."))
        body = f"""
<section class='hero' style='padding: 80px 5% 60px'>
  <h1>{headline}</h1>
</section>
<section>
  <div class='contact-grid'>
    <div class='contact-info'>
      <h2>Get in Touch</h2>
      <p>{body_text}</p>
      <div class='contact-detail'><span class='icon'>📧</span><span>hello@{name.lower().replace(' ', '')}.com</span></div>
      <div class='contact-detail'><span class='icon'>📍</span><span>Add your address here</span></div>
      <div class='contact-detail'><span class='icon'>🕐</span><span>Mon–Fri, 9am–6pm</span></div>
    </div>
    <form onsubmit='return false'>
      <input type='text' placeholder='Your Name' required />
      <input type='email' placeholder='Your Email' required />
      <input type='tel' placeholder='Phone (optional)' />
      <textarea placeholder='How can we help?' rows='5' required></textarea>
      <button type='submit' class='btn' style='background:var(--primary);color:white;padding:12px 28px'>Send Message</button>
    </form>
  </div>
</section>"""
        return self._wrap(f"Contact — {name}", css, nav, body, c)

    def _emoji_for_type(self, c) -> str:
        desc = " ".join(str(v) for v in c.values()).lower()
        m = {
            "hair": "✂️", "beauty": "💄", "spa": "🧖", "gym": "💪",
            "restaurant": "🍽️", "cafe": "☕", "bakery": "🥐",
            "dentist": "🦷", "doctor": "🏥", "law": "⚖️",
            "tech": "💻", "flower": "🌸", "hotel": "🏨",
            "pet": "🐾", "jewelry": "💍", "clothing": "👔",
        }
        for kw, emoji in m.items():
            if kw in desc:
                return emoji
        return "🌐"
