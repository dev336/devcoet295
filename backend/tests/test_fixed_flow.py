from app import app

def test_live_ai_returns_matches():
    app.config.update({"TESTING": True})
    c = app.test_client()
    r = c.post('/api/live-chat', json={'question':'find 2 bedroom properties'})
    assert r.status_code == 200
    data = r.get_json()
    assert len(data['assistant']['matches']) > 0

def test_detail_page_from_live_result():
    app.config.update({"TESTING": True})
    c = app.test_client()
    r = c.get('/api/live-search?q=find%202%20bedroom%20properties&force=true')
    assert r.status_code == 200
    item = r.get_json()['results'][0]
    d = c.get('/property-detail/' + item['id'])
    assert d.status_code == 200
    assert b'Book Viewing / Inquiry' in d.data
