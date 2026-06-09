from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Any
import hashlib
import json
import os
import re
import time
import urllib.parse

import requests
from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).resolve().parents[1]
CACHE_DIR = BASE_DIR / "cache"
CACHE_DIR.mkdir(exist_ok=True)

CACHE_SECONDS = int(os.getenv("LIVE_CACHE_SECONDS", "30"))
REQUEST_TIMEOUT = float(os.getenv("LIVE_REQUEST_TIMEOUT", "3"))
MAX_WORKERS = int(os.getenv("LIVE_MAX_WORKERS", "6"))
ENABLE_LIVE_DISCOVERY = os.getenv("ENABLE_LIVE_DISCOVERY", "true").lower() in ("true", "1", "yes")

NON_REGINA_WORDS = [
    "airdrie", "bonnyville", "calgary", "edmonton", "saskatoon", "moose jaw",
    "prince albert", "red deer", "lloydminster", "medicine hat", "winnipeg"
]

BAD_URLS = {
    "https://avanarentals.com/",
    "https://avanarentals.com/regina",
    "https://avanarentals.com/regina/",
}

def now_iso():
    return datetime.now(timezone.utc).isoformat()

def norm(url: str) -> str:
    return (url or "").split("?")[0].rstrip("/")

def is_bad(url: str) -> bool:
    return not url or norm(url) in {norm(x) for x in BAD_URLS}

def make_id(*parts: str) -> str:
    return hashlib.sha1("|".join(str(p or "") for p in parts).encode()).hexdigest()[:14]

def clean(text: str) -> str:
    return " ".join((text or "").replace("\n"," ").replace("\t"," ").split())

def abs_url(base, href):
    return urllib.parse.urljoin(base, href or "")

def is_regina_relevant(text: str, url: str) -> bool:
    combo = f"{text} {url}".lower()
    if any(word in combo for word in NON_REGINA_WORDS):
        return False
    return "regina" in combo or "/regina" in combo or "yqr" in combo

def has_real_listing_details(text: str) -> bool:
    t = (text or "").lower()
    has_beds = bool(re.search(r"\b\d+\s*(bed|bedroom|br)\b", t)) or "bachelor" in t or "studio" in t
    has_rent = bool(re.search(r"\$\s*[0-9][0-9,]{2,5}", t))
    has_address = bool(re.search(r"\b(regina|street|st\.|avenue|ave|road|rd|drive|dr|boulevard|blvd|place|court|lane)\b", t))
    return has_beds or has_rent or has_address

def load_sources() -> List[Dict[str, Any]]:
    path = BASE_DIR / "data" / "source_catalog.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []

def load_proper_listings() -> List[Dict[str, Any]]:
    path = BASE_DIR / "data" / "proper_regina_listings.json"
    if not path.exists():
        path = BASE_DIR / "data" / "exact_property_pages.json"
    rows = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    out = []
    for item in rows:
        item = dict(item)
        if is_bad(item.get("source_url", "")):
            continue
        if item.get("source_type") != "marketplace_portal" and item.get("bedrooms", 0) == 0:
            # No fake "0 bed" cards unless it is a marketplace portal.
            continue
        item.setdefault("id", make_id(item.get("company_name"), item.get("title"), item.get("source_url")))
        item.setdefault("fetched_at", "proper-source")
        out.append(item)
    return out

def cache_path(q, max_price, bedrooms):
    raw = json.dumps({"q":q, "max":max_price, "beds":bedrooms}, sort_keys=True)
    return CACHE_DIR / f"live_{hashlib.sha1(raw.encode()).hexdigest()}.json"

def read_cache(path: Path):
    if not path.exists():
        return None
    if time.time() - path.stat().st_mtime > CACHE_SECONDS:
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None

def write_cache(path, data):
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")

def request_page(url):
    return requests.get(
        url,
        headers={"User-Agent": "PropertyRentalAssistantStudentProject/clean-regina-listings"},
        timeout=REQUEST_TIMEOUT,
        allow_redirects=True
    )

def parse_price(text):
    prices = []
    for m in re.findall(r"\$\s*([0-9][0-9,]{2,5})", text or ""):
        try:
            prices.append(int(m.replace(",","")))
        except Exception:
            pass
    return min(prices) if prices else 0

def parse_beds(text):
    t = (text or "").lower()
    if "studio" in t or "bachelor" in t:
        return 0
    m = re.search(r"(\d+)\s*(?:bed|bedroom|br)\b", t)
    return int(m.group(1)) if m else 0

def parse_baths(text):
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:bath|bathroom)\b", (text or "").lower())
    if not m:
        return 1
    try:
        return int(float(m.group(1)))
    except Exception:
        return 1

def build_discovered(company, title, url, text):
    text = clean(text)
    price = parse_price(text)
    beds = parse_beds(text)
    # Do not create fake 0-bed listings from weak links.
    if beds == 0 and "studio" not in text.lower() and "bachelor" not in text.lower():
        return None
    return {
        "id": make_id(company, title, url),
        "title": title[:120] or f"{company} Regina Rental",
        "company_name": company,
        "location": "Regina",
        "address": "Check source",
        "rent_price": price,
        "price_display": f"${price:,}/month" if price else "See original listing",
        "bedrooms": beds,
        "bathrooms": parse_baths(text),
        "parking": "Parking mentioned" if "parking" in text.lower() else "Check source",
        "pet_policy": "Pet info mentioned" if "pet" in text.lower() else "Check source",
        "amenities": "Check source",
        "description": text[:450] or "Open the source page to confirm details and availability.",
        "image_url": "https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=900",
        "source_url": url,
        "availability": "Check original source",
        "source_type": "live_discovered_regina_listing",
        "fetched_at": now_iso(),
    }

def quick_discover_source(source):
    start = time.time()
    company = source["company"]
    url = source["url"]
    listings = []
    try:
        response = request_page(url)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        candidates = []
        for selector in ["article", "[class*='listing']", "[class*='property']", "[class*='card']", "a[href]"]:
            candidates.extend(soup.select(selector))
        seen = set()
        for node in candidates[:80]:
            text = clean(node.get_text(" ", strip=True))
            link = node.find("a", href=True)
            if node.name == "a" and node.get("href"):
                link = node
            href = norm(abs_url(url, link.get("href"))) if link else norm(url)
            if is_bad(href) or href in seen:
                continue
            seen.add(href)
            combo = f"{text} {href}"
            if not is_regina_relevant(combo, href):
                continue
            if not has_real_listing_details(combo):
                continue
            # Strict city pages filter: reject Avenue Living city navigation like Airdrie/Bonnyville.
            if "/residential/cities/" in href.lower() and "regina" not in href.lower():
                continue
            title_node = node.find(["h1","h2","h3","h4"])
            title = clean(title_node.get_text(" ", strip=True)) if title_node else ""
            if not title and link:
                title = clean(link.get_text(" ", strip=True))
            title = title or f"{company} Regina Rental"
            item = build_discovered(company, title, href, combo)
            if item:
                listings.append(item)
    except Exception as exc:
        return {"source": company, "url": url, "ok": False, "count": 0, "elapsed_ms": int((time.time()-start)*1000), "error": str(exc), "listings": []}
    return {"source": company, "url": url, "ok": True, "count": len(listings), "elapsed_ms": int((time.time()-start)*1000), "error": None, "listings": listings[:10]}

def requested_beds(query, bedrooms):
    try:
        if bedrooms != "":
            return int(bedrooms)
    except Exception:
        pass
    m = re.search(r"(\d+)\s*(?:bed|bedroom|br)", (query or "").lower())
    return int(m.group(1)) if m else None

def score(item, query, maxp, beds):
    hay = " ".join(str(item.get(k,"")) for k in ["title","company_name","location","address","description","amenities","parking","pet_policy"]).lower()
    q = (query or "").lower()
    s = 0
    if beds is not None:
        s += 120 if item.get("bedrooms") == beds else -90
    if maxp and item.get("rent_price",0):
        s += 60 if item["rent_price"] <= maxp else -70
    for w in ["avana","mainstreet","avenue","boardwalk","broadstreet","deveraux","rentals.ca","rentfaster","kijiji","downtown","east","west","north","south","parking","pet","keller","anaquod","vedette","university","harbour","albert"]:
        if w in q and w in hay:
            s += 30
    if item.get("source_type","").startswith("proper"):
        s += 70
    if item.get("source_type") == "live_discovered_regina_listing":
        s += 45
    if item.get("rent_price",0):
        s += 12
    return s

def filter_items(items, query="", max_price="", bedrooms=""):
    try:
        maxp = int(max_price) if max_price else 0
    except Exception:
        maxp = 0
    beds = requested_beds(query, bedrooms)
    q = (query or "").lower()
    terms = [w for w in ["avana","mainstreet","avenue","boardwalk","broadstreet","deveraux","rentals.ca","rentfaster","kijiji","downtown","east","west","north","south","parking","pet","keller","anaquod","vedette","university","harbour","albert"] if w in q]
    filtered = []
    for item in items:
        if is_bad(item.get("source_url","")):
            continue
        if item.get("source_type") == "marketplace_portal":
            # Marketplace portals only show for marketplace searches or as final fallback.
            if not any(term in q for term in ["marketplace","rentals.ca","rentfaster","kijiji","all"]):
                continue
        if beds is not None and item.get("bedrooms") != beds:
            continue
        if maxp and item.get("rent_price",0) and item["rent_price"] > maxp:
            continue
        hay = " ".join(str(item.get(k,"")) for k in ["title","company_name","location","address","description","amenities","parking","pet_policy"]).lower()
        if terms and not any(t in hay for t in terms):
            continue
        filtered.append(item)
    if not filtered:
        # Broaden to proper listing/property pages only, not fake city links.
        filtered = [i for i in items if i.get("source_type") != "marketplace_portal" and not is_bad(i.get("source_url",""))]
    filtered.sort(key=lambda x: (-score(x, query, maxp, beds), x.get("rent_price",0) or 999999))
    return filtered

def dedupe(items):
    seen = set()
    out = []
    for item in items:
        key = norm(item.get("source_url","")) + "|" + str(item.get("bedrooms")) + "|" + item.get("title","")
        if key not in seen and not is_bad(item.get("source_url","")):
            seen.add(key)
            out.append(item)
    return out

def get_live_or_exact_property(property_id):
    for f in CACHE_DIR.glob("live_*.json"):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            for item in data.get("results", []):
                if str(item.get("id")) == str(property_id):
                    return item
        except Exception:
            pass
    for item in load_proper_listings():
        if str(item.get("id")) == str(property_id):
            return item
    return None

def live_search(query="", max_price="", bedrooms="", force=False):
    cp = cache_path(query, max_price, bedrooms)
    if not force:
        cached = read_cache(cp)
        if cached:
            cached["cache_hit"] = True
            return cached

    source_status = []
    discovered = []
    sources = load_sources()
    if ENABLE_LIVE_DISCOVERY:
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
            futures = [ex.submit(quick_discover_source, s) for s in sources]
            try:
                for fut in as_completed(futures, timeout=REQUEST_TIMEOUT * min(MAX_WORKERS, max(len(sources), 1)) + 4):
                    try:
                        res = fut.result(timeout=0)
                        source_status.append({k: res[k] for k in ["source","url","ok","count","elapsed_ms","error"]})
                        discovered.extend(res.get("listings", []))
                    except Exception:
                        pass
            except Exception:
                pass

    proper = load_proper_listings()
    combined = dedupe(discovered + proper)
    results = filter_items(combined, query, max_price, bedrooms)

    data = {
        "mode": "clean_real_regina_listings",
        "cache_hit": False,
        "cache_seconds": CACHE_SECONDS,
        "sources_configured": len(sources),
        "fetched_at": now_iso(),
        "query": query,
        "max_price": max_price,
        "bedrooms": bedrooms,
        "source_status": source_status or [{"source":"Proper Regina listings","url":"curated source data","ok":True,"count":len(proper),"elapsed_ms":0,"error":None}],
        "count": len(results),
        "results": results,
        "note": "Only Regina-relevant property/listing cards with meaningful bedroom/details are shown. Other-city navigation links are filtered out.",
    }
    write_cache(cp, data)
    return data
