from fastapi.testclient import TestClient
from app.main import app


def test_health_endpoint():
    with TestClient(app) as client:
        response = client.get('/health')
    assert response.status_code == 200
    assert 'status' in response.json()


def test_chat_rejects_short_question():
    with TestClient(app) as client:
        response = client.post('/api/chat', json={'question': ''})
    assert response.status_code == 422
