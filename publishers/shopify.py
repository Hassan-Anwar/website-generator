"""
Shopify publisher — creates pages, products, collections, and navigation
on an existing Shopify store via the Admin REST API.

Requires:
  shop_domain  — e.g. "my-store.myshopify.com"
  access_token — Admin API access token (starts with shpat_)
"""

import json
import urllib.request
import urllib.error


class ShopifyPublisher:
    API_VERSION = "2024-01"

    def __init__(self, shop_domain: str, access_token: str):
        self.domain = shop_domain.rstrip("/").replace("https://", "").replace("http://", "")
        self.token = access_token
        self.base = f"https://{self.domain}/admin/api/{self.API_VERSION}"
        self.errors = []

    # ── HTTP helpers ──────────────────────────────────────────────────────

    def _req(self, method: str, path: str, body: dict = None):
        url = f"{self.base}{path}"
        data = json.dumps(body).encode() if body else None
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "X-Shopify-Access-Token": self.token,
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            method=method,
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.loads(r.read().decode()), None
        except urllib.error.HTTPError as e:
            body_text = e.read().decode()
            return None, f"HTTP {e.code}: {body_text[:200]}"
        except Exception as e:
            return None, str(e)

    # ── Validation ────────────────────────────────────────────────────────

    def validate(self) -> tuple:
        """Returns (ok: bool, message: str)"""
        data, err = self._req("GET", "/shop.json")
        if err:
            return False, f"Could not connect to Shopify store: {err}"
        shop_name = data.get("shop", {}).get("name", "Unknown")
        return True, f"Connected to store: {shop_name}"

    # ── Main publish ──────────────────────────────────────────────────────

    def publish(self, content: dict) -> dict:
        """
        content: output of ai_content.generate_site_content()
        Returns {"success": bool, "url": str, "created": [...], "errors": [...]}
        """
        created = []
        self.errors = []

        # 1. Create static pages
        pages_cfg = [
            ("About Us", self._build_about_html(content)),
            ("Contact", self._build_contact_html(content)),
            ("FAQ", self._build_faq_html(content)),
        ]
        for title, html in pages_cfg:
            result, err = self._req("POST", "/pages.json", {
                "page": {"title": title, "body_html": html, "published": True}
            })
            if err:
                self.errors.append(f"Page '{title}': {err}")
            else:
                created.append(f"Page: {title}")

        # 2. Create collections
        for col_name in content.get("collections", []):
            result, err = self._req("POST", "/custom_collections.json", {
                "custom_collection": {"title": col_name, "published": True}
            })
            if err:
                self.errors.append(f"Collection '{col_name}': {err}")
            else:
                created.append(f"Collection: {col_name}")

        # 3. Create products
        for prod in content.get("products", []):
            result, err = self._req("POST", "/products.json", {
                "product": {
                    "title": prod["title"],
                    "body_html": f"<p>{prod['description']}</p>",
                    "variants": [{"price": str(prod.get("price", "0.00"))}],
                    "status": "active",
                }
            })
            if err:
                self.errors.append(f"Product '{prod['title']}': {err}")
            else:
                created.append(f"Product: {prod['title']}")

        # 4. Update shop metafields with tagline
        tagline = content.get("tagline", "")
        if tagline:
            self._req("POST", "/metafields.json", {
                "metafield": {
                    "namespace": "global",
                    "key": "tagline",
                    "value": tagline,
                    "type": "single_line_text_field",
                }
            })

        store_url = f"https://{self.domain}"
        return {
            "success": len(created) > 0,
            "url": store_url,
            "admin_url": f"https://{self.domain}/admin",
            "created": created,
            "errors": self.errors,
            "note": (
                "Pages, products, and collections have been created on your store. "
                "Open the Shopify admin to customise your theme and homepage layout."
            ),
        }

    # ── HTML builders ─────────────────────────────────────────────────────

    def _build_about_html(self, c: dict) -> str:
        about = c.get("pages", {}).get("about", {})
        name = c.get("business_name", "Us")
        tagline = c.get("tagline", "")
        body = about.get("body", f"<p>Welcome to {name}.</p>")
        values = about.get("values", [])
        vals_html = "".join(
            f"<li><strong>{v['title']}</strong> — {v['body']}</li>"
            for v in values
        )
        return f"""
<h1>About {name}</h1>
<p><em>{tagline}</em></p>
{body}
{f'<h2>Our Values</h2><ul>{vals_html}</ul>' if vals_html else ''}
"""

    def _build_contact_html(self, c: dict) -> str:
        contact = c.get("pages", {}).get("contact", {})
        name = c.get("business_name", "Us")
        return f"""
<h1>{contact.get('headline', f'Contact {name}')}</h1>
<p>{contact.get('body', 'We\'d love to hear from you.')}</p>
<p>Use the form below to get in touch and we\'ll respond within one business day.</p>
"""

    def _build_faq_html(self, c: dict) -> str:
        name = c.get("business_name", "Us")
        is_ecom = bool(c.get("products"))
        faqs = [
            ("How do I place an order?", "Simply browse our store, add items to your cart, and check out securely online."),
            ("What is your return policy?", "We accept returns within 30 days of purchase, provided items are in original condition."),
            ("How long does shipping take?", "Standard delivery takes 3–5 business days. Express options are available at checkout."),
            ("How can I contact you?", f"Visit our Contact page or email us and the {name} team will respond within one business day."),
        ] if is_ecom else [
            ("How do I book an appointment?", "You can book online, call us, or send a message through our Contact page."),
            ("What are your opening hours?", "Please check our Contact page for current opening hours."),
            ("Do you offer a free consultation?", f"Yes — contact {name} today to arrange a free initial consultation."),
            ("How can I get in touch?", f"Visit our Contact page and the {name} team will get back to you promptly."),
        ]
        items_html = "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in faqs)
        return f"<h1>Frequently Asked Questions</h1>{items_html}"
