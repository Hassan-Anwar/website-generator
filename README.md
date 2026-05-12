# 🌐 Website Generator

Turn any real business into a ready-to-launch website setup guide — automatically.

Choose your platform: **Shopify**, **Webflow**, **Wix**, **Wix eCommerce**, or **Framer**.

---

## ✨ Features

- 🔍 **Google Places integration** — fetch real business data (name, address, hours, reviews, rating)
- ✏️ **Manual entry fallback** — works without an API key
- 🗂️ **5 platform generators** — each produces a tailored, actionable setup guide
- 🎨 **Smart branding** — auto-suggests colours, fonts, and taglines based on business type
- 📋 **Copy & download** — export your guide as a Markdown file
- 🌙 **Dark UI** — clean multi-step wizard interface

---

## 🚀 Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/hassananwar79/website-generator.git
cd website-generator
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your environment (optional)

```bash
cp .env.example .env
```

Edit `.env` and add your Google Places API key:

```
GOOGLE_PLACES_API_KEY=your_key_here
```

> The app works **without** an API key — users can enter business details manually.

### 5. Run the app

```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000) in your browser.

---

## 🔑 Getting a Google Places API Key

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select an existing one)
3. Go to **APIs & Services → Library**
4. Search for **Places API** and enable it
5. Go to **APIs & Services → Credentials → Create Credentials → API Key**
6. Copy the key into your `.env` file

---

## 🗂️ Platform Comparison

| Platform | Best For | Type |
|----------|----------|------|
| 🛍️ **Shopify** | Product stores, ecommerce at scale | eCommerce |
| 🏪 **Wix eCommerce** | Simple online shops, no-code | eCommerce |
| 🌐 **Wix** | Restaurants, salons, local businesses | Service / Info |
| ⚡ **Webflow** | Professional service sites, CMS | Service / Info |
| 🎨 **Framer** | Agencies, luxury brands, creative studios | Creative / Premium |

---

## 📁 Project Structure

```
website-generator/
├── app.py                    # Flask application & API routes
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variable template
├── .gitignore
│
├── generators/               # Platform-specific output generators
│   ├── __init__.py
│   ├── base.py               # Shared helpers (colours, fonts, services)
│   ├── shopify.py
│   ├── webflow.py
│   ├── wix.py
│   ├── wix_ecommerce.py
│   └── framer.py
│
├── templates/
│   └── index.html            # Main HTML (multi-step wizard)
│
└── static/
    ├── css/styles.css        # Dark theme UI styles
    └── js/app.js             # Frontend logic
```

---

## 🛠️ How It Works

1. **Search** — User enters a business name/location or Google Maps URL. The app queries the Google Places API to extract real data (or the user enters it manually).
2. **Preview** — The business profile is shown for the user to confirm before anything is generated.
3. **Choose Platform** — User picks from Shopify, Webflow, Wix, Wix eCommerce, or Framer.
4. **Generate** — The relevant generator produces a complete Markdown setup guide with:
   - Branding (colours, fonts, tagline)
   - Page structure & copy
   - Platform-specific recommendations (themes, apps, CMS, animations)
   - Next steps with links

---

## 📄 License

MIT — free to use and modify.
