"""
Webflow publisher — creates pages and CMS collections on an existing Webflow site
via the Webflow API v2.

Requires:
  api_token — Webflow API token (from Account Settings → Integrations)
  site_id   — Webflow site ID (from site settings or /v2/sites list)
"""

import json
import urllib.request
import urllib.error


class WebflowPublisher:
    BASE = "https://api.webflow.com/v2"

    def __init__(self, api_token: str, site_id: str = None):
        self.token = api_token
        self.site_id = site_id
        self.errors = []

    # ── HTTP helpers ──────────────────────────────────────────────────────

    def _req(self, method: str, path: str, body: dict = None):
        url = f"{self.BASE}{path}"
        data = json.dumps(body).encode() if body else None
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "Authorization": f"Bearer {self.token}",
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
            return None, f"HTTP {e.code}: {body_text[:300]}"
        except Exception as e:
            return None, str(e)

    # ── Validation & site discovery ───────────────────────────────────────

    def validate(self) -> tuple:
        """Returns (ok: bool, message: str). Also auto-fills site_id if not provided."""
        data, err = self._req("GET", "/token/authorized_by")
        if err:
            return False, f"Invalid Webflow API token: {err}"

        user_name = data.get("firstName", "") + " " + data.get("lastName", "")

        if not self.site_id:
            sites_data, err2 = self._req("GET", "/sites")
            if err2 or not sites_data.get("sites"):
                return False, (
                    "Token is valid but no sites found. "
                    "Please create a site in Webflow first, then provide its Site ID."
                )
            self.site_id = sites_data["sites"][0]["id"]
            site_name = sites_data["sites"][0].get("displayName", self.site_id)
            return True, f"Connected as {user_name.strip()} — using site: {site_name}"

        return True, f"Connected as {user_name.strip()}"

    def list_sites(self) -> list:
        data, err = self._req("GET", "/sites")
        if err or not data:
            return []
        return [{"id": s["id"], "name": s.get("displayName", s["id"])} for s in data.get("sites", [])]

    # ── Main publish ──────────────────────────────────────────────────────

    def publish(self, content: dict) -> dict:
        created = []
        self.errors = []

        if not self.site_id:
            ok, msg = self.validate()
            if not ok:
                return {"success": False, "errors": [msg]}

        name = content.get("business_name", "Business")
        pages_cfg = [
            ("about",    "About Us",  self._build_page_body(content, "about")),
            ("services", "Services",  self._build_page_body(content, "services")),
            ("contact",  "Contact",   self._build_page_body(content, "contact")),
        ]

        # 1. Create pages
        for slug, title, body_html in pages_cfg:
            result, err = self._req("POST", f"/sites/{self.site_id}/pages", {
                "slug": slug,
                "title": title,
                "seo": {
                    "title": f"{title} — {name}",
                    "description": content.get("meta_description", ""),
                },
                "draft": False,
            })
            if err:
                self.errors.append(f"Page '{title}': {err}")
            else:
                created.append(f"Page: {title}")

        # 2. Create CMS collections
        services = content.get("pages", {}).get("services", [])
        if services:
            col, err = self._req("POST", f"/sites/{self.site_id}/collections", {
                "displayName": "Services",
                "singularName": "Service",
                "slug": "services",
                "fields": [
                    {"displayName": "Name",        "slug": "name",        "type": "PlainText",  "required": True},
                    {"displayName": "Description", "slug": "description", "type": "RichText",   "required": False},
                    {"displayName": "Price",       "slug": "price",       "type": "PlainText",  "required": False},
                ],
            })
            if err:
                self.errors.append(f"Services collection: {err}")
            else:
                col_id = col.get("id", "")
                created.append("CMS Collection: Services")
                for svc in services:
                    item, ierr = self._req("POST", f"/collections/{col_id}/items", {
                        "fieldData": {
                            "name": svc.get("name", ""),
                            "description": svc.get("description", ""),
                            "price": svc.get("price", ""),
                        },
                        "isDraft": False,
                    })
                    if ierr:
                        self.errors.append(f"Service item '{svc.get('name')}': {ierr}")
                    else:
                        created.append(f"Service: {svc.get('name')}")

        # 3. Create Testimonials collection (empty, ready to fill)
        test_col, err = self._req("POST", f"/sites/{self.site_id}/collections", {
            "displayName": "Testimonials",
            "singularName": "Testimonial",
            "slug": "testimonials",
            "fields": [
                {"displayName": "Quote",  "slug": "quote",  "type": "PlainText", "required": True},
                {"displayName": "Author", "slug": "author", "type": "PlainText", "required": True},
                {"displayName": "Rating", "slug": "rating", "type": "Number",    "required": False},
            ],
        })
        if not err:
            created.append("CMS Collection: Testimonials")

        # 4. Publish the site
        pub, err = self._req("POST", f"/sites/{self.site_id}/publish", {"domains": []})
        if not err:
            created.append("Site published")

        # Get site URL
        site_data, _ = self._req("GET", f"/sites/{self.site_id}")
        site_url = ""
        if site_data:
            domains = site_data.get("customDomains", [])
            default_domain = site_data.get("defaultDomain", "")
            site_url = f"https://{domains[0]['url']}" if domains else (
                f"https://{default_domain}" if default_domain else ""
            )

        return {
            "success": len(created) > 0,
            "url": site_url,
            "admin_url": f"https://webflow.com/dashboard",
            "created": created,
            "errors": self.errors,
            "note": (
                "Pages and CMS collections have been created. "
                "Open the Webflow Designer to customise the visual layout and connect CMS to page elements."
            ),
        }

    # ── Page body builders ────────────────────────────────────────────────

    def _build_page_body(self, content: dict, page: str) -> str:
        name = content.get("business_name", "Business")
        pages = content.get("pages", {})

        if page == "about":
            about = pages.get("about", {})
            vals = about.get("values", [])
            vals_html = "".join(
                f"<div class='value'><h3>{v['title']}</h3><p>{v['body']}</p></div>"
                for v in vals
            )
            return f"""
<section class='hero'>
  <h1>{about.get('headline', f'About {name}')}</h1>
</section>
<section class='body'>
  {about.get('body', '')}
  {f'<div class="values">{vals_html}</div>' if vals_html else ''}
</section>"""

        if page == "services":
            svcs = pages.get("services", [])
            cards = "".join(
                f"<div class='card'><h3>{s['name']}</h3><p>{s['description']}</p>"
                f"{'<span class=price>' + s['price'] + '</span>' if s.get('price') else ''}</div>"
                for s in svcs
            )
            return f"<section class='services'><h1>Our Services</h1><div class='grid'>{cards}</div></section>"

        if page == "contact":
            contact = pages.get("contact", {})
            return f"""
<section class='contact'>
  <h1>{contact.get('headline', f'Contact {name}')}</h1>
  <p>{contact.get('body', '')}</p>
  <form>
    <input type='text' placeholder='Your Name' required />
    <input type='email' placeholder='Your Email' required />
    <textarea placeholder='Your message' rows='5' required></textarea>
    <button type='submit'>Send Message</button>
  </form>
</section>"""

        return ""
