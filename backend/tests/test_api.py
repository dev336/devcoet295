import pytest
from app import app
from db import init_db
@pytest.fixture()
def client():
    init_db(True); app.config.update({'TESTING':True}); return app.test_client()
def test_health(client): assert client.get('/api/health').status_code == 200
def test_list_properties(client): assert client.get('/api/properties').get_json()['count'] >= 1
def test_filter_properties(client):
    data=client.get('/api/properties?max_price=1400&bedrooms=2').get_json()['results']
    for item in data: assert item['rent_price'] <= 1400 and item['bedrooms'] == 2
def test_crud(client):
    payload={'title':'Test Listing','company_name':'Test Co','location':'Regina','address':'1 Test','rent_price':999,'bedrooms':1,'bathrooms':1,'parking':'Yes','pet_policy':'Pets allowed','amenities':'Laundry','description':'Test','image_url':'https://example.com/a.jpg','source_url':'https://example.com/listing','availability':'Available'}
    r=client.post('/api/properties',json=payload); assert r.status_code == 201; pid=r.get_json()['id']
    assert client.put(f'/api/properties/{pid}',json={'rent_price':1099}).get_json()['rent_price'] == 1099
    assert client.delete(f'/api/properties/{pid}').get_json()['deleted'] is True
def test_chat(client):
    data=client.post('/api/chat',json={'question':'Find 2 bedroom under $1500 with parking'}).get_json()
    assert 'answer' in data and 'matches' in data
