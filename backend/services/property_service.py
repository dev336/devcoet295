from typing import Dict, Any, List
from db import get_connection

ALLOWED_SORTS = {
    "rent_asc": "CASE WHEN rent_price = 0 THEN 1 ELSE 0 END, rent_price ASC",
    "rent_desc": "CASE WHEN rent_price = 0 THEN 1 ELSE 0 END, rent_price DESC",
    "bedrooms_asc": "bedrooms ASC",
    "bedrooms_desc": "bedrooms DESC",
    "newest": "created_at DESC",
}

REQUIRED = ["title", "company_name", "location", "source_url"]
INT_FIELDS = ["rent_price", "bedrooms", "bathrooms"]
FIELDS = [
    "title", "company_name", "location", "address", "rent_price", "price_display",
    "bedrooms", "bathrooms", "parking", "pet_policy", "amenities", "description",
    "image_url", "source_url", "availability", "source_type",
]


def rowdict(row):
    return dict(row) if row else None


def validate(data: Dict[str, Any], partial: bool = False) -> None:
    if not partial:
        missing = [field for field in REQUIRED if data.get(field) in (None, "")]
        if missing:
            raise ValueError("Missing required fields: " + ", ".join(missing))

    for field in INT_FIELDS:
        if field in data and data.get(field) not in (None, ""):
            try:
                if int(data[field]) < 0:
                    raise ValueError
            except Exception:
                raise ValueError(f"{field} must be a non-negative number")

    if data.get("source_url") and not str(data["source_url"]).startswith(("http://", "https://")):
        raise ValueError("source_url must start with http:// or https://")


def normalize(data: Dict[str, Any]) -> Dict[str, Any]:
    clean = {field: data.get(field) for field in FIELDS}
    clean["rent_price"] = int(clean.get("rent_price") or 0)
    clean["bedrooms"] = int(clean.get("bedrooms") or 0)
    clean["bathrooms"] = int(clean.get("bathrooms") or 1)
    clean["price_display"] = clean.get("price_display") or (
        f"${clean['rent_price']:,}/month" if clean["rent_price"] else "See original listing"
    )
    clean["availability"] = clean.get("availability") or "Check source"
    clean["source_type"] = clean.get("source_type") or "manual"
    clean["address"] = clean.get("address") or "Check source"
    clean["parking"] = clean.get("parking") or "Check source"
    clean["pet_policy"] = clean.get("pet_policy") or "Check source"
    clean["amenities"] = clean.get("amenities") or "Check source"
    clean["description"] = clean.get("description") or "Open original source for details."
    clean["image_url"] = clean.get("image_url") or "https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=900"
    return clean


def list_properties(filters) -> List[Dict[str, Any]]:
    query = "SELECT * FROM properties WHERE 1=1"
    params = []

    keyword = filters.get("q", "").strip()
    if keyword:
        query += " AND (title LIKE ? OR location LIKE ? OR company_name LIKE ? OR amenities LIKE ? OR description LIKE ? OR address LIKE ?)"
        like = f"%{keyword}%"
        params += [like] * 6

    for key, col in [("location", "location"), ("company_name", "company_name")]:
        value = filters.get(key, "").strip()
        if value:
            query += f" AND {col} LIKE ?"
            params.append(f"%{value}%")

    if filters.get("min_price") not in (None, ""):
        query += " AND (rent_price = 0 OR rent_price >= ?)"
        params.append(int(filters.get("min_price")))

    if filters.get("max_price") not in (None, ""):
        query += " AND (rent_price = 0 OR rent_price <= ?)"
        params.append(int(filters.get("max_price")))

    if filters.get("bedrooms") not in (None, ""):
        query += " AND bedrooms = ?"
        params.append(int(filters.get("bedrooms")))

    if filters.get("bathrooms") not in (None, ""):
        query += " AND bathrooms >= ?"
        params.append(int(filters.get("bathrooms")))

    if str(filters.get("pet_friendly", "")).lower() in ("true", "1", "yes"):
        query += " AND pet_policy NOT LIKE ?"
        params.append("%no pets%")

    if str(filters.get("parking", "")).lower() in ("true", "1", "yes"):
        query += " AND parking NOT LIKE ?"
        params.append("%no%")

    sort_sql = ALLOWED_SORTS.get(filters.get("sort", "rent_asc"), ALLOWED_SORTS["rent_asc"])
    query += " ORDER BY " + sort_sql

    conn = get_connection()
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [rowdict(row) for row in rows]


def get_property(pid: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM properties WHERE id=?", (pid,)).fetchone()
    conn.close()
    return rowdict(row)


def create_property(data: Dict[str, Any]) -> Dict[str, Any]:
    validate(data)
    clean = normalize(data)
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO properties (" + ",".join(FIELDS) + ") VALUES (" + ",".join(["?"] * len(FIELDS)) + ")",
        [clean[field] for field in FIELDS],
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return get_property(new_id)


def update_property(pid: int, data: Dict[str, Any]):
    if not get_property(pid):
        return None
    validate(data, partial=True)
    updates = []
    params = []
    for field in FIELDS:
        if field in data:
            value = data[field]
            if field in INT_FIELDS and value not in (None, ""):
                value = int(value)
            updates.append(f"{field}=?")
            params.append(value)
    if not updates:
        return get_property(pid)
    params.append(pid)
    conn = get_connection()
    conn.execute(
        "UPDATE properties SET " + ",".join(updates) + ", last_updated=CURRENT_TIMESTAMP WHERE id=?",
        params,
    )
    conn.commit()
    conn.close()
    return get_property(pid)


def delete_property(pid: int) -> bool:
    conn = get_connection()
    cursor = conn.execute("DELETE FROM properties WHERE id=?", (pid,))
    conn.commit()
    ok = cursor.rowcount > 0
    conn.close()
    return ok


def upsert_imported_property(data: Dict[str, Any]) -> Dict[str, Any]:
    title = data.get("title", "")
    source_url = data.get("source_url", "")
    conn = get_connection()
    row = conn.execute(
        "SELECT id FROM properties WHERE source_url=? AND title=?",
        (source_url, title),
    ).fetchone()
    conn.close()
    if row:
        return update_property(row["id"], data)
    return create_property(data)
