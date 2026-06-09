import app as app_module


def fake_live_search(query='', max_price='', bedrooms='', force=False):
    return {
        'mode': 'reactive_live_search',
        'cache_hit': False,
        'fetched_at': 'test-time',
        'query': query,
        'max_price': max_price,
        'bedrooms': bedrooms,
        'source_status': [
            {'source': 'Test Source', 'url': 'https://example.com', 'ok': True, 'count': 1, 'elapsed_ms': 1, 'error': None}
        ],
        'count': 1,
        'results': [
            {
                'id': 'test1',
                'title': 'Test Live Listing',
                'company_name': 'Test Source',
                'location': 'Regina',
                'address': '1 Test Street',
                'rent_price': 1200,
                'price_display': '$1,200/month',
                'bedrooms': 1,
                'bathrooms': 1,
                'parking': 'Parking mentioned',
                'pet_policy': 'Check source',
                'amenities': 'Laundry',
                'description': 'Test live listing',
                'image_url': 'https://example.com/img.jpg',
                'source_url': 'https://example.com/listing',
                'availability': 'Live source result',
                'source_type': 'live_fetch',
                'fetched_at': 'test-time',
            }
        ],
        'note': 'test',
    }


def test_live_search_endpoint_exists(monkeypatch):
    monkeypatch.setattr(app_module, 'live_search', fake_live_search)
    app_module.app.config.update({'TESTING': True})
    client = app_module.app.test_client()
    response = client.get('/api/live-search?q=regina')
    assert response.status_code == 200
    data = response.get_json()
    assert 'source_status' in data
    assert 'results' in data
    assert data['mode'] == 'reactive_live_search'


def test_live_chat_endpoint_exists(monkeypatch):
    monkeypatch.setattr(app_module, 'live_search', fake_live_search)
    app_module.app.config.update({'TESTING': True})
    client = app_module.app.test_client()
    response = client.post('/api/live-chat', json={'question': 'Find 1 bedroom in Regina'})
    assert response.status_code == 200
    data = response.get_json()
    assert 'assistant' in data
    assert 'live_search' in data
    assert data['live_search']['count'] == 1
