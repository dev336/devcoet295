import re
from typing import List, Dict, Any

def prefs(question: str):
    q = (question or "").lower()
    b = re.search(r"(\d+)\s*(?:bed|bedroom|br)", q)
    p = re.search(r"(?:under|below|max|less than)\s*\$?\s*([0-9,]{3,6})", q)
    return {
        "bedrooms": int(b.group(1)) if b else None,
        "max_price": int(p.group(1).replace(",", "")) if p else None,
        "pet": "pet" in q or "dog" in q or "cat" in q,
        "parking": "parking" in q or "garage" in q,
        "location_terms": [w for w in ["downtown","east","west","north","south","harbour","university","regina"] if w in q],
    }

def score(item, pref):
    text = " ".join(str(item.get(k, "")) for k in ["title","location","address","description","amenities","parking","pet_policy","company_name"]).lower()
    s = 0
    if item.get("source_type") == "marketplace_portal":
        s -= 50
    if pref["bedrooms"] is not None:
        s += 80 if item.get("bedrooms") == pref["bedrooms"] else -50
    if pref["max_price"]:
        price = item.get("rent_price", 0)
        if price and price <= pref["max_price"]:
            s += 35
        elif price:
            s -= 25
    if pref["pet"] and "pet" in text:
        s += 20
    if pref["parking"] and "parking" in text:
        s += 20
    for term in pref["location_terms"]:
        if term in text:
            s += 18
    if item.get("source_type","").startswith("proper"):
        s += 35
    if item.get("rent_price", 0):
        s += 8
    return s

def answer_live_question(question: str, listings: List[Dict[str, Any]], source_status: List[Dict[str, Any]]) -> Dict[str, Any]:
    pref = prefs(question)
    real_listings = [x for x in listings if x.get("source_type") != "marketplace_portal"]
    pool = real_listings or listings
    ranked = sorted(pool, key=lambda x: score(x, pref), reverse=True)
    top = ranked[:5]

    if not top:
        return {
            "answer": "I could not find a close Regina listing. Try “2 bedrooms”, “3 bedrooms”, “Avana”, “Broadstreet”, or “downtown”.",
            "matches": [],
            "preferences": pref,
            "agent_type": "clean_local_ai"
        }

    lines = ["Here are the best Regina matches I found:"]
    for i, item in enumerate(top, 1):
        price = item.get("price_display") or ("$" + str(item.get("rent_price")) + "/month" if item.get("rent_price") else "See original listing")
        lines.append(f"{i}. {item.get('title')} — {price}, {item.get('bedrooms')} bed, {item.get('company_name')}.")
    lines.append("Tap a property card below to view details.")

    return {
        "answer": "\n".join(lines),
        "matches": top,
        "preferences": pref,
        "agent_type": "clean_local_ai"
    }
