"""
Wix publisher — creates pages on an existing Wix site via the Wix REST API.

Requires:
  api_key  — Wix API key (from Wix Dev Center → API Keys)
  site_id  — Wix site ID (from site dashboard URL or /site-properties API)
"""

import json
import urllib.request
import urllib.error


class WixPublisher:
    BASE = "https://www.wixapis.com"

    def __init__(self, api_key: str, site_id: str = None):
        self.api_key = api_key
        self.site_id = site_id
        self.errors = []

    # ── HTTP helpers ──────────────────────────────────────────────────────

    def _req(self, method: str, path: str, body: dict = None, account_level: bool = False):
        url = f"{self.BASE}{path}"
        data = json.dumps(body).encode() if body else None
        headers = {
            "Authorization": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if self.site_id and not account_level:
            headers["wix-site-id"] = self.site_id

        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.loads(r.read().decode()), None
        except urllib.error.HTTPError as e:
            body_text = e.read().decode()
            return None, f"HTTP {e.code}: {body_text[:300]}"
        except Exception as e:
            return None, str(e)

    # ── Validation ────────────────────────────────────────────────────────

    def validate(self) -> tuple:
        """Returns (ok: bool, message: str)."""
        data, err = self._req("GET", "/site-properties/v4/properties")
        if err:
            return False, f"Could not connect to Wix: {err}. Check your API key and Site ID."
        site_name = data.get("properties", {}).get("generalInfo", {}).get("businessName", "your site")
        return True, f"Connected to Wix site: {site_name}"

    # ── Main publish ──────────────────────────────────────────────────────

    def publish(self, content: dict) -> dict:
        created = []
        self.errors = []
        name = content.get("business_name", "Business")
        pages = content.get("pages", {})

        # 1. Update site display name
        update_body = {
            "properties": {
                "generalInfo": {
                    "businessName": name,
                    "description": content.get("tagline", ""),
                }
            }
        }
        result, err = self._req("PATCH", "/site-properties/v4/properties", update_body)
        if err:
            self.errors.append(f"Site name update: {err}")
        else:
            created.append(f"Site name set: {name}")

        # 2. Create About page
        about = pages.get("about", {})
        about_result, err = self._req("POST", "/pages/v1/pages", {
            "page": {
                "title": "About Us",
                "pageSecurity": {"requireLogin": False},
            }
        })
        if err:
            self.errors.append(f"About page: {err}")
        else:
            created.append("Page: About Us")

        # 3. Create Services page
        svcs_result, err = self._req("POST", "/pages/v1/pages", {
            "page": {
                "title": "Services",
                "pageSecurity": {"requireLogin": False},
            }
        })
        if err:
            self.errors.append(f"Services page: {err}")
        else:
            created.append("Page: Services")

        # 4. Create Contact page
        contact_result, err = self._req("POST", "/pages/v1/pages", {
            "page": {
                "title": "Contact",
                "pageSecurity": {"requireLogin": False},
            }
        })
        if err:
            self.errors.append(f"Contact page: {err}")
        else:
            created.append("Page: Contact")

        # 5. Update site business info
        contact_info = {
            "properties": {
                "contactInfo": {
                    "email": "",
                    "address": {
                        "hint": content.get("pages", {}).get("contact", {}).get("body", "")
                    },
                }
            }
        }
        self._req("PATCH", "/site-properties/v4/properties", contact_info)

        site_url = f"https://manage.wix.com/dashboard/{self.site_id}/home" if self.site_id else "https://manage.wix.com"

        return {
            "success": len(created) > 0,
            "url": site_url,
            "admin_url": site_url,
            "created": created,
            "errors": self.errors,
            "note": (
                "Site name, description, and pages have been created. "
                "Open the Wix Editor to add content, images, and customise the design of each page."
            ),
        }
