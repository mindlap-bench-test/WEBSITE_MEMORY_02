import pytest
import json
from app import create_app, db


@pytest.fixture
def app():
    app = create_app("testing")
    with app.app_context():
        yield app
        db.session.remove()


@pytest.fixture
def client(app):
    return app.test_client()


def test_health_check(client):
    response = client.get("/api/pages/health")
    assert response.status_code == 200
    assert response.json["status"] == "ok"


def test_create_page(client):
    payload = {
        "url": "https://example.com",
        "title": "Example Page",
        "summary": "A test page",
        "keywords": "test, example",
        "topics": "testing",
        "entities": "Example Inc",
        "reading_duration": 10,
        "notes": "Important page",
        "highlights": "Key highlight",
    }

    response = client.post(
        "/api/pages",
        data=json.dumps(payload),
        content_type="application/json"
    )

    assert response.status_code == 201
    data = response.json
    assert data["url"] == "https://example.com"
    assert data["title"] == "Example Page"
    assert data["visit_count"] == 1


def test_list_pages(client):
    payload = {
        "url": "https://example.com",
        "title": "Example Page",
    }

    client.post("/api/pages", data=json.dumps(payload), content_type="application/json")

    response = client.get("/api/pages")
    assert response.status_code == 200
    data = response.json
    assert data["total"] == 1
    assert len(data["data"]) == 1
    assert data["data"][0]["url"] == "https://example.com"


def test_get_page(client):
    payload = {
        "url": "https://example.com",
        "title": "Example Page",
    }

    create_response = client.post(
        "/api/pages",
        data=json.dumps(payload),
        content_type="application/json"
    )
    page_id = create_response.json["id"]

    response = client.get(f"/api/pages/{page_id}")
    assert response.status_code == 200
    assert response.json["url"] == "https://example.com"


def test_get_nonexistent_page(client):
    response = client.get("/api/pages/9999")
    assert response.status_code == 404


def test_update_page(client):
    payload = {
        "url": "https://example.com",
        "title": "Original Title",
    }

    create_response = client.post(
        "/api/pages",
        data=json.dumps(payload),
        content_type="application/json"
    )
    page_id = create_response.json["id"]

    update_payload = {"title": "Updated Title", "summary": "New summary"}
    response = client.put(
        f"/api/pages/{page_id}",
        data=json.dumps(update_payload),
        content_type="application/json"
    )

    assert response.status_code == 200
    assert response.json["title"] == "Updated Title"
    assert response.json["summary"] == "New summary"


def test_delete_page(client):
    payload = {
        "url": "https://example.com",
        "title": "Example Page",
    }

    create_response = client.post(
        "/api/pages",
        data=json.dumps(payload),
        content_type="application/json"
    )
    page_id = create_response.json["id"]

    response = client.delete(f"/api/pages/{page_id}")
    assert response.status_code == 200

    get_response = client.get(f"/api/pages/{page_id}")
    assert get_response.status_code == 404


def test_duplicate_url_increments_visit_count(client):
    payload = {
        "url": "https://example.com",
        "title": "Example Page",
    }

    response1 = client.post(
        "/api/pages",
        data=json.dumps(payload),
        content_type="application/json"
    )
    page_id = response1.json["id"]
    assert response1.json["visit_count"] == 1

    response2 = client.post(
        "/api/pages",
        data=json.dumps(payload),
        content_type="application/json"
    )
    assert response2.status_code == 200
    assert response2.json["id"] == page_id
    assert response2.json["visit_count"] == 2
