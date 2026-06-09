from app import app

def test_ai_returns_matches():
    app.config.update({"TESTING": True})
    client = app.test_client()
    response = client.post("/api/live-chat", json={"question": "find 3 bedroom houses"})
    assert response.status_code == 200
    data = response.get_json()
    assert len(data["assistant"]["matches"]) > 0

def test_no_avana_regina_homepage_in_results():
    app.config.update({"TESTING": True})
    client = app.test_client()
    response = client.get("/api/live-search?q=Avana&force=true")
    assert response.status_code == 200
    data = response.get_json()
    for item in data["results"]:
        assert item["source_url"].rstrip("/") != "https://avanarentals.com/regina"

def test_detail_page_has_booking_button():
    app.config.update({"TESTING": True})
    client = app.test_client()
    response = client.get("/property-detail/avana-2151-anaquod-2b")
    assert response.status_code == 200
    assert b"Book Viewing / Inquiry" in response.data
