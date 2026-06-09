"""
Improved property fetching module.

For demo reliability, this module imports verified public-source listings from
backend/data/verified_public_listings.json. These records point to real public
rental company pages. Availability and prices can change, so users are always
redirected to the original source website.

Optional live fetch:
- Set ENABLE_LIVE_FETCH=true in .env
- The Avana Regina page is parsed with a lightweight regex because it exposes
  prices/addresses in simple text.
- Mainstreet/Avenue/Boardwalk are kept as verified source-page imports because
  their structures can be dynamic and may change.
"""

from pathlib import Path
import json
import os
import re
from typing import List, Dict
import requests
from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).resolve().parents[1]
VERIFIED_FILE = BASE_DIR / "data" / "verified_public_listings.json"

SOURCE_PAGES = [
    "https://www.mainst.biz/apartments/regina",
    "https://www.avenueliving.ca/residential/cities/regina",
    "https://avanarentals.com/regina/",
    "https://www.bwalk.com/en-ca/apartments-for-rent-in-regina",
]

def load_verified_public_listings() -> List[Dict]:
    return json.loads(VERIFIED_FILE.read_text(encoding="utf-8"))

def fetch_text(url: str) -> str:
    headers = {
        "User-Agent": "PropertyRentalAssistantStudentProject/2.0 (+educational demo)",
        "Accept": "text/html,application/xhtml+xml",
    }
    response = requests.get(url, headers=headers, timeout=12)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    return " ".join(soup.get_text(" ", strip=True).split())

def parse_avana_regina_live() -> List[Dict]:
    """
    Parses visible text from Avana's Regina page for simple listing patterns.
    Falls back safely if the page changes.
    """
    url = "https://avanarentals.com/regina/"
    text = fetch_text(url)
    results = []

    pattern = re.compile(
        r"(Available Now.*?)bed\s+(\d+).*?bathtub\s+([\d.]+).*?square_foot\s+(\d+).*?([^$]{5,90}Regina,\s*SK)\s*\$(\d[\d,]*)/month",
        re.IGNORECASE
    )

    for match in pattern.finditer(text):
        beds = int(match.group(2))
        baths = int(float(match.group(3)))
        sqft = match.group(4)
        address = " ".join(match.group(5).split())
        price = int(match.group(6).replace(",", ""))
        title = f"Avana Regina - {address.replace(' Regina, SK', '')}"

        results.append({
            "title": title[:120],
            "company_name": "Avana Rentals",
            "location": "Regina",
            "address": address,
            "rent_price": price,
            "price_display": f"${price:,}/month",
            "bedrooms": beds,
            "bathrooms": baths,
            "parking": "See original listing",
            "pet_policy": "See original listing",
            "amenities": f"{beds} bed, {baths} bath, {sqft} sq ft",
            "description": "Live parsed Avana Regina rental listing. Confirm availability and details on original source.",
            "image_url": "https://images.unsplash.com/photo-1564013799919-ab600027ffc6?w=900",
            "source_url": url,
            "availability": "Available Now on source at fetch time",
            "source_type": "live_fetch"
        })

    # Limit to avoid flooding demo database
    return results[:20]

def fetch_all_listings() -> List[Dict]:
    verified = load_verified_public_listings()

    if os.getenv("ENABLE_LIVE_FETCH", "false").lower() != "true":
        return verified

    live = []
    try:
        live.extend(parse_avana_regina_live())
    except Exception:
        pass

    # Keep verified source pages as fallback and supplement
    seen = set()
    combined = []
    for item in live + verified:
        key = (item.get("title"), item.get("source_url"), item.get("address"))
        if key not in seen:
            combined.append(item)
            seen.add(key)
    return combined
