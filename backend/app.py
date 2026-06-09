from pathlib import Path
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, request, render_template
from flask_cors import CORS

from db import init_db, get_connection
from services.property_service import (
    list_properties,
    get_property,
    create_property,
    update_property,
    delete_property,
    upsert_imported_property,
)
from services.agent import answer_question
from services.scraper import fetch_all_listings
from services.live_fetcher import live_search, get_live_or_exact_property

load_dotenv()

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": os.getenv("CORS_ORIGINS", "*")}})


@app.route("/")
def home():
    return jsonify({
        "project": "Property Rental Inquiry Assistant",
        "type": "Reactive mobile rental search with Flask API",
        "status": "ready",
        "recommended_demo": "/live",
        "offline_demo": "/demo",
        "api": {
            "health": "/api/health",
            "stored_properties": "/api/properties",
            "reactive_live_search": "/api/live-search",
            "live_ai_assistant": "/api/live-chat",
            "stored_ai_assistant": "/api/chat",
        },
    })


@app.route("/demo")
def demo():
    return render_template("demo.html")


@app.route("/live")
def live_demo():
    return render_template("live_demo.html")


@app.route("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "database": "sqlite",
        "ai": "Gemini-ready with strong local fallback",
        "live_search": "enabled",
        "version": "reactive-live-final",
    })


@app.route("/api/properties", methods=["GET"])
def api_list_properties():
    try:
        rows = list_properties(request.args)
        return jsonify({"count": len(rows), "results": rows})
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/api/properties/<int:pid>", methods=["GET"])
def api_get_property(pid):
    item = get_property(pid)
    if not item:
        return jsonify({"error": "Property not found"}), 404
    return jsonify(item)


@app.route("/api/properties", methods=["POST"])
def api_create_property():
    try:
        return jsonify(create_property(request.get_json() or {})), 201
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/api/properties/<int:pid>", methods=["PUT"])
def api_update_property(pid):
    try:
        item = update_property(pid, request.get_json() or {})
        if not item:
            return jsonify({"error": "Property not found"}), 404
        return jsonify(item)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/api/properties/<int:pid>", methods=["DELETE"])
def api_delete_property(pid):
    if not delete_property(pid):
        return jsonify({"error": "Property not found"}), 404
    return jsonify({"deleted": True, "id": pid})


@app.route("/api/fetch/import", methods=["POST"])
def api_fetch_import():
    saved = []
    for listing in fetch_all_listings():
        try:
            saved.append(upsert_imported_property(listing))
        except Exception as exc:
            saved.append({"error": str(exc), "source_url": listing.get("source_url")})
    return jsonify({"imported": len(saved), "results": saved})


@app.route("/api/live-search", methods=["GET"])
def api_live_search():
    query = request.args.get("q", "")
    max_price = request.args.get("max_price", "")
    bedrooms = request.args.get("bedrooms", "")
    force = request.args.get("force", "").lower() in ("true", "1", "yes")
    result = live_search(query=query, max_price=max_price, bedrooms=bedrooms, force=force)
    return jsonify(result)


@app.route("/api/chat", methods=["POST"])
def api_chat():
    return jsonify(answer_question((request.get_json() or {}).get("question", "")))


@app.route("/api/live-chat", methods=["POST"])
def api_live_chat():
    data = request.get_json() or {}
    question = data.get("question", "")
    max_price = str(data.get("max_price", "") or "")
    bedrooms = str(data.get("bedrooms", "") or "")
    force = bool(data.get("force", False))

    live = live_search(query=question, max_price=max_price, bedrooms=bedrooms, force=force)

    from services.strong_agent import answer_live_question
    assistant = answer_live_question(question, live.get("results", []), live.get("source_status", []))

    return jsonify({
        "question": question,
        "live_search": live,
        "assistant": assistant,
    })



@app.route("/property-detail/<property_id>")
def live_property_detail(property_id):
    item = get_live_or_exact_property(property_id)
    if not item:
        return render_template("property_detail_live.html", listing=None), 404
    return render_template("property_detail_live.html", listing=item)

@app.route("/api/live-property/<property_id>", methods=["GET"])
def api_live_property_detail(property_id):
    item = get_live_or_exact_property(property_id)
    if not item:
        return jsonify({"error": "Property not found"}), 404
    return jsonify(item)


@app.route("/api/dynamic-sync-status", methods=["GET"])
def api_dynamic_sync_status():
    import os
    return jsonify({
        "dynamic_sync": True,
        "cache_seconds": os.getenv("LIVE_CACHE_SECONDS", "60"),
        "validate_exact_urls": os.getenv("VALIDATE_EXACT_URLS", "true"),
        "enabled_sources": ["Mainstreet Equity", "Avenue Living", "Avana Rentals", "Boardwalk"],
        "note": "Searches fetch current public source pages, validate exact URLs, and hide removed/dead listings."
    })


@app.route("/api/source-catalog", methods=["GET"])
def api_source_catalog():
    import json
    from pathlib import Path
    path = Path(__file__).resolve().parent / "data" / "source_catalog.json"
    sources = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    return jsonify({"count": len(sources), "sources": sources})

@app.route("/api/inquiries", methods=["GET"])
def api_inquiries():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM inquiries ORDER BY created_at DESC LIMIT 25").fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])


if __name__ == "__main__":
    db_path = Path(__file__).resolve().parent / os.getenv("DATABASE_PATH", "database.db")
    if not db_path.exists():
        init_db(True)
    app.run(host="0.0.0.0", port=5000, debug=True)
