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


def test_search_by_query(client):
    # Create test pages
    pages = [
        {
            "url": "https://oauth.io/article1",
            "title": "OAuth Authentication Guide",
            "summary": "Complete guide to OAuth",
            "topics": "authentication",
            "keywords": "oauth, security",
        },
        {
            "url": "https://jwt.io/article2",
            "title": "JWT Tokens Explained",
            "summary": "Understanding JWT tokens",
            "topics": "authentication",
            "keywords": "jwt, tokens",
        },
        {
            "url": "https://example.com/article3",
            "title": "REST API Design",
            "summary": "Best practices for REST APIs",
            "topics": "api",
            "keywords": "rest, api, design",
        },
    ]

    for payload in pages:
        client.post(
            "/api/pages",
            data=json.dumps(payload),
            content_type="application/json"
        )

    # Search for OAuth articles
    response = client.get("/api/pages/search?query=OAuth")
    assert response.status_code == 200
    data = response.json
    assert data["total"] == 1
    assert data["data"][0]["title"] == "OAuth Authentication Guide"

    # Search for JWT tokens
    response = client.get("/api/pages/search?query=JWT")
    assert response.status_code == 200
    data = response.json
    assert data["total"] == 1
    assert data["data"][0]["title"] == "JWT Tokens Explained"

    # Search for authentication
    response = client.get("/api/pages/search?query=authentication")
    assert response.status_code == 200
    data = response.json
    assert data["total"] == 2


def test_search_by_domain(client):
    pages = [
        {
            "url": "https://oauth.io/guide",
            "title": "OAuth Guide",
            "topics": "authentication",
        },
        {
            "url": "https://jwt.io/intro",
            "title": "JWT Intro",
            "topics": "authentication",
        },
        {
            "url": "https://example.com/api",
            "title": "Example API",
            "topics": "api",
        },
    ]

    for payload in pages:
        client.post(
            "/api/pages",
            data=json.dumps(payload),
            content_type="application/json"
        )

    # Search by domain
    response = client.get("/api/pages/search?domain=oauth.io")
    assert response.status_code == 200
    data = response.json
    assert data["total"] == 1
    assert "oauth.io" in data["data"][0]["url"]


def test_search_by_topic(client):
    pages = [
        {
            "url": "https://example.com/auth1",
            "title": "Auth Article 1",
            "topics": "authentication",
        },
        {
            "url": "https://example.com/auth2",
            "title": "Auth Article 2",
            "topics": "authentication",
        },
        {
            "url": "https://example.com/api",
            "title": "API Article",
            "topics": "api",
        },
    ]

    for payload in pages:
        client.post(
            "/api/pages",
            data=json.dumps(payload),
            content_type="application/json"
        )

    # Search by topic
    response = client.get("/api/pages/search?topics=authentication")
    assert response.status_code == 200
    data = response.json
    assert data["total"] == 2

    # Search by multiple topics
    response = client.get("/api/pages/search?topics=authentication,api")
    assert response.status_code == 200
    data = response.json
    assert data["total"] == 3


def test_search_with_pagination(client):
    # Create multiple pages
    for i in range(5):
        payload = {
            "url": f"https://example.com/article{i}",
            "title": f"Article {i}",
            "topics": "testing",
        }
        client.post(
            "/api/pages",
            data=json.dumps(payload),
            content_type="application/json"
        )

    # Get first page
    response = client.get("/api/pages/search?query=article&limit=2&offset=0")
    assert response.status_code == 200
    data = response.json
    assert data["total"] == 5
    assert len(data["data"]) == 2
    assert data["offset"] == 0
    assert data["limit"] == 2

    # Get second page
    response = client.get("/api/pages/search?query=article&limit=2&offset=2")
    assert response.status_code == 200
    data = response.json
    assert len(data["data"]) == 2
    assert data["offset"] == 2


def test_search_empty_query(client):
    payload = {
        "url": "https://example.com/test",
        "title": "Test Page",
    }
    client.post(
        "/api/pages",
        data=json.dumps(payload),
        content_type="application/json"
    )

    # Empty query should return all pages
    response = client.get("/api/pages/search")
    assert response.status_code == 200
    data = response.json
    assert data["total"] == 1


def test_search_no_results(client):
    payload = {
        "url": "https://example.com/test",
        "title": "Test Page",
        "topics": "testing",
    }
    client.post(
        "/api/pages",
        data=json.dumps(payload),
        content_type="application/json"
    )

    # Search for non-existent term
    response = client.get("/api/pages/search?query=nonexistent")
    assert response.status_code == 200
    data = response.json
    assert data["total"] == 0
    assert len(data["data"]) == 0


def test_search_combined_filters(client):
    # Create pages with different dates and topics
    payload = {
        "url": "https://oauth.io/guide",
        "title": "OAuth Guide",
        "topics": "authentication",
        "keywords": "oauth, security",
    }
    client.post(
        "/api/pages",
        data=json.dumps(payload),
        content_type="application/json"
    )

    # Search with multiple filters
    response = client.get(
        "/api/pages/search?query=oauth&domain=oauth.io&topics=authentication"
    )
    assert response.status_code == 200
    data = response.json
    assert data["total"] == 1
    assert data["data"][0]["title"] == "OAuth Guide"
