from app import app

def test_dynamic_sync_status():
    app.config.update({"TESTING": True})
    client = app.test_client()
    response = client.get("/api/dynamic-sync-status")
    assert response.status_code == 200
    data = response.get_json()
    assert data["dynamic_sync"] is True

def test_live_search_blocks_generic_homepages():
    app.config.update({"TESTING": True})
    client = app.test_client()
    response = client.get("/api/live-search?q=Avana&force=true")
    assert response.status_code == 200
    data = response.get_json()
    bad = {
        "https://avanarentals.com/regina",
        "https://avanarentals.com/regina/",
        "https://avanarentals.com/",
    }
    for item in data["results"]:
        assert item["source_url"].rstrip("/") not in {x.rstrip("/") for x in bad}
