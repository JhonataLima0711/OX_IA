from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_home_serves_frontend():
    response = client.get('/')
    assert response.status_code == 200
    assert 'OX IA' in response.text
    assert 'app.js' in response.text
    assert 'style.css' in response.text

def test_static_assets_are_online():
    for path in ('/static/style.css', '/static/app.js', '/static/favicon.svg'):
        response = client.get(path)
        assert response.status_code == 200

def test_health_endpoint():
    response = client.get('/api/health')
    assert response.status_code == 200
    assert response.json()['status'] == 'online'

def test_calculation_without_database():
    response = client.post('/api/chat', json={'message': 'Quanto é 25 * 18?'})
    assert response.status_code == 200
    assert '450' in response.json()['reply']
