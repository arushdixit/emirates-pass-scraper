"""
Emirates My Emirates Pass — Offer Scraper

Uses Playwright to:
1. Load the My Emirates Pass page
2. Iterate through all category tabs (Dining, Mind & Body, Leisure, Retail & Shopping)
3. Click "Load more offers" repeatedly until all offers in each tab are visible
4. Extract every offer card from the DOM
5. Save results to JSON and CSV
"""

import json
import csv
import os
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PwTimeout

URL = "https://www.emirates.com/ae/english/experience/my-emirates-pass/"
OUTPUT_DIR = "offers_output"

# Tab IDs matching the DOM anchor elements
TABS = [
    {"id": "dining", "label": "Dining Experience"},
    {"id": "mind-and-body", "label": "Mind & Body"},
    {"id": "leisure", "label": "Leisure"},
    {"id": "retail-shopping", "label": "Retail & Shopping"},
]


def accept_cookies(page):
    """Dismiss cookie banner if present."""
    try:
        btn = page.locator("button:has-text('Accept'), button:has-text('ACCEPT COOKIES')")
        if btn.count() > 0:
            btn.first.click()
            page.wait_for_timeout(1000)
            print("  ✓ Cookie banner dismissed")
    except Exception:
        pass


def click_load_more(page):
    """Keep clicking 'Load more offers' until the button disappears."""
    round_num = 0
    while True:
        load_btn = page.locator("button[aria-label='Load more offers']")
        try:
            if load_btn.count() == 0 or not load_btn.first.is_visible():
                print(f"    ✓ All offers loaded ({round_num} clicks)")
                break

            load_btn.first.scroll_into_view_if_needed()
            page.wait_for_timeout(500)
            load_btn.first.click()
            round_num += 1
            page.wait_for_timeout(2500)
            print(f"    … Load more (round {round_num})")
        except PwTimeout:
            print(f"    ✓ Timed out — all offers loaded ({round_num} clicks)")
            break
        except Exception as e:
            print(f"    ✓ Stopped: {e}")
            break


def extract_offers_from_tab(page, category, tab_index):
    """Pull structured data from every visible offer card in the current tab."""
    offers = []
    # Scope to the active tab panel to avoid re-scraping previous tabs' cards
    panel = page.locator(f"#tabList__2__{tab_index}")
    if panel.count() == 0:
        # Fallback: grab all cards
        cards = page.locator("div.offers-layout__display__item")
    else:
        cards = panel.locator("div.offers-layout__display__item")
    count = cards.count()

    for i in range(count):
        card = cards.nth(i)
        try:
            offer = {"category": category}

            # Brand name (e.g. "Blume Dubai")
            el = card.locator("p.offers-layout__category")
            if el.count() > 0:
                offer["brand"] = el.first.inner_text().strip()

            # Title (e.g. "Blume Dubai Mall")
            el = card.locator("h2.offers-layout__title")
            if el.count() > 0:
                offer["title"] = el.first.inner_text().strip()

            # Discount / offer description
            el = card.locator("div.offers-layout__discover")
            if el.count() > 0:
                offer["discount"] = el.first.inner_text().strip()

            # Location (e.g. "Dubai, Downtown")
            el = card.locator("div.offers-layout__external__link")
            if el.count() > 0:
                offer["location"] = el.first.inner_text().strip()

            # Link
            el = card.locator("div.offers-layout__cta--learn-more a")
            if el.count() > 0:
                href = el.first.get_attribute("href") or ""
                if href:
                    offer["link"] = href if href.startswith("http") else f"https://www.emirates.com{href}"

            # Image (background-image on .offers-layout__image)
            el = card.locator("div.offers-layout__image")
            if el.count() > 0:
                style = el.first.get_attribute("style") or ""
                if "url(" in style:
                    url = style.split("url(")[-1].split(")")[0].strip("\"' ")
                    offer["image_url"] = url

            if offer.get("title") or offer.get("brand"):
                offers.append(offer)
        except Exception as e:
            print(f"    ⚠ Error on card {i}: {e}")

    return offers


def save_results(offers):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")

    # JSON
    json_path = os.path.join(OUTPUT_DIR, f"emirates_pass_offers_{ts}.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(offers, f, indent=2, ensure_ascii=False)
    print(f"\n  → JSON: {json_path}")

    # CSV
    if offers:
        csv_path = os.path.join(OUTPUT_DIR, f"emirates_pass_offers_{ts}.csv")
        fieldnames = ["category", "brand", "title", "discount", "location", "link", "image_url"]
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(offers)
        print(f"  → CSV:  {csv_path}")

    # Also write to data/offers.json for Vercel deployment
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    os.makedirs(data_dir, exist_ok=True)
    vercel_path = os.path.join(data_dir, "offers.json")
    with open(vercel_path, "w", encoding="utf-8") as f:
        json.dump(offers, f, indent=2, ensure_ascii=False)
    print(f"  → Vercel data: {vercel_path}")


def scrape(headless=True):
    all_offers = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=headless)
        context = browser.new_context(
            viewport={"width": 1280, "height": 900},
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
        )
        page = context.new_page()

        print(f"Loading {URL} …")
        page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(8000)
        accept_cookies(page)

        for tab_index, tab in enumerate(TABS):
            print(f"\n📂 Tab: {tab['label']}")

            # Click the tab
            tab_link = page.locator(f"a#{tab['id']}")
            if tab_link.count() == 0:
                print(f"  ⚠ Tab '{tab['label']}' not found, skipping")
                continue

            tab_link.click()
            page.wait_for_timeout(3000)

            # Load all offers in this tab
            click_load_more(page)

            # Extract from this tab panel only
            offers = extract_offers_from_tab(page, tab["label"], tab_index)
            all_offers.extend(offers)
            print(f"    Extracted {len(offers)} offers")

        print(f"\n{'='*50}")
        print(f"✅ Total offers scraped: {len(all_offers)}")
        save_results(all_offers)
        browser.close()

    return all_offers


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Scrape My Emirates Pass offers")
    parser.add_argument("--headed", action="store_true", help="Run browser in headed mode (visible)")
    args = parser.parse_args()

    scrape(headless=not args.headed)
