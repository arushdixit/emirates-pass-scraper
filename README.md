# My Emirates Pass — Offer Scraper & Explorer

Scrapes all 700+ offers from the [My Emirates Pass](https://www.emirates.com/ae/english/experience/my-emirates-pass/) website and lets you explore them in a searchable web app with grid and map views.

## How It Works

The Emirates website loads offers 9 at a time behind a "Load more offers" button. The scraper uses [Playwright](https://playwright.dev/python/) to automate a headless browser that:

1. Opens the page and dismisses the cookie banner
2. Clicks through all 4 category tabs (Dining, Mind & Body, Leisure, Retail & Shopping)
3. Repeatedly clicks "Load more offers" in each tab until every offer is loaded
4. Extracts structured data from the DOM (brand, title, discount, location, link, image)
5. Saves everything to JSON and CSV

## Setup

```bash
# Install dependencies
pip install playwright

# Install browser binary (one-time)
python -m playwright install chromium
```

## Usage

### 1. Scrape offers

```bash
python scrape.py
```

This runs headless by default. To watch the browser while it scrapes:

```bash
python scrape.py --headed
```

Output is saved to `offers_output/` as both JSON and CSV.

### 2. Explore offers in the web app

```bash
python serve.py
```

Open **http://localhost:8000** in your browser.

#### Features

- **Grid view** — responsive card layout with images, discounts, and links
- **Map view** — interactive Leaflet map with markers for 57 areas across the UAE; click a marker to browse offers at that location
- **Search** — real-time text search across brands, titles, discounts, and locations
- **Category filter** — pill buttons for each offer category
- **Area filter** — dropdown grouped by city (Dubai, Abu Dhabi, Sharjah, etc.)

## Project Structure

```
├── scrape.py          # Playwright scraper
├── serve.py           # Lightweight Python HTTP server (stdlib only)
├── index.html         # Single-page web app (vanilla JS + Leaflet)
├── requirements.txt
└── offers_output/     # Generated JSON and CSV files
```
