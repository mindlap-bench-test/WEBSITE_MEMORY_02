import pytest
import json
from app import create_app, db
from app.models import Page


@pytest.fixture
def app():
    """Create app with test database."""
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


class TestPageCapture:
    """Test page capture endpoint."""

    def test_capture_new_page(self, client):
        """Test capturing a new page."""
        response = client.post('/api/pages/capture', json={
            'url': 'https://example.com/article',
            'title': 'Test Article',
            'content': 'This is a test article about programming. It contains information about Python. Python is a great programming language.',
            'notes': 'Good article',
            'highlights': ['programming', 'Python'],
        })

        assert response.status_code == 201
        data = response.get_json()

        assert data['url'] == 'https://example.com/article'
        assert data['title'] == 'Test Article'
        assert data['notes'] == 'Good article'
        assert data['highlights'] == ['programming', 'Python']
        assert data['visit_count'] == 1

        # Check metadata extraction
        assert data['summary'] is not None
        assert data['keywords'] is not None
        assert len(data['keywords']) > 0
        assert data['topics'] is not None
        assert data['reading_duration'] > 0

    def test_capture_page_without_title(self, client):
        """Test capturing a page without title."""
        response = client.post('/api/pages/capture', json={
            'url': 'https://example.com/page',
            'content': 'Page content here.',
        })

        assert response.status_code == 201
        data = response.get_json()

        assert data['title'] is None
        assert data['url'] == 'https://example.com/page'

    def test_capture_duplicate_url(self, client):
        """Test capturing same URL twice (should increment visit_count)."""
        content1 = 'First version of the content.'
        content2 = 'Second version with more details about the topic.'

        # Capture first time
        response1 = client.post('/api/pages/capture', json={
            'url': 'https://example.com/page',
            'title': 'Page v1',
            'content': content1,
        })
        assert response1.status_code == 201
        data1 = response1.get_json()
        assert data1['visit_count'] == 1

        # Capture same URL again
        response2 = client.post('/api/pages/capture', json={
            'url': 'https://example.com/page',
            'title': 'Page v2',
            'content': content2,
        })
        assert response2.status_code == 201
        data2 = response2.get_json()

        assert data2['visit_count'] == 2
        assert data2['id'] == data1['id']  # Same page object
        assert data2['title'] == 'Page v2'  # Updated title
        # Metadata should be re-extracted from new content
        assert data2['reading_duration'] > 0

    def test_capture_invalid_json(self, client):
        """Test capturing with invalid JSON."""
        response = client.post('/api/pages/capture', json={
            'url': 'https://example.com/page',
            # Missing 'content' which is required
        })

        assert response.status_code == 400

    def test_get_page(self, client):
        """Test retrieving a captured page."""
        # First capture
        capture_response = client.post('/api/pages/capture', json={
            'url': 'https://example.com/test',
            'title': 'Test Page',
            'content': 'Test content here.',
        })
        page_id = capture_response.get_json()['id']

        # Get page
        response = client.get(f'/api/pages/{page_id}')

        assert response.status_code == 200
        data = response.get_json()
        assert data['id'] == page_id
        assert data['url'] == 'https://example.com/test'
        assert data['title'] == 'Test Page'

    def test_get_nonexistent_page(self, client):
        """Test retrieving a page that doesn't exist."""
        response = client.get('/api/pages/999')

        assert response.status_code == 404

    def test_list_pages(self, client):
        """Test listing pages."""
        # Capture multiple pages
        for i in range(3):
            client.post('/api/pages/capture', json={
                'url': f'https://example.com/page{i}',
                'title': f'Page {i}',
                'content': f'Content for page {i}.',
            })

        # List all
        response = client.get('/api/pages')

        assert response.status_code == 200
        data = response.get_json()
        assert data['total'] == 3
        assert len(data['pages']) == 3
        assert data['offset'] == 0
        assert data['limit'] == 10

    def test_list_pages_with_pagination(self, client):
        """Test pagination in page listing."""
        # Capture 5 pages
        for i in range(5):
            client.post('/api/pages/capture', json={
                'url': f'https://example.com/page{i}',
                'title': f'Page {i}',
                'content': f'Content {i}.',
            })

        # Get first 2
        response = client.get('/api/pages?limit=2&offset=0')

        assert response.status_code == 200
        data = response.get_json()
        assert len(data['pages']) == 2
        assert data['total'] == 5

    def test_search_pages_by_url(self, client):
        """Test searching pages by URL."""
        client.post('/api/pages/capture', json={
            'url': 'https://blog.example.com/article',
            'title': 'Blog Article',
            'content': 'Content here.',
        })

        response = client.get('/api/pages/search?q=blog')

        assert response.status_code == 200
        data = response.get_json()
        assert data['total'] == 1
        assert data['pages'][0]['url'] == 'https://blog.example.com/article'

    def test_update_page_notes(self, client):
        """Test updating page notes."""
        # Capture
        capture_response = client.post('/api/pages/capture', json={
            'url': 'https://example.com/test',
            'title': 'Test',
            'content': 'Content.',
        })
        page_id = capture_response.get_json()['id']

        # Update
        response = client.put(f'/api/pages/{page_id}', json={
            'notes': 'Updated notes',
        })

        assert response.status_code == 200
        data = response.get_json()
        assert data['notes'] == 'Updated notes'

    def test_update_page_content_reextracts_metadata(self, client):
        """Test that updating content re-extracts metadata."""
        # Capture with short content
        capture_response = client.post('/api/pages/capture', json={
            'url': 'https://example.com/test',
            'title': 'Test',
            'content': 'Short.',
        })
        page_id = capture_response.get_json()['id']
        old_reading_duration = capture_response.get_json()['reading_duration']

        # Update with longer content
        long_content = ' '.join(['word'] * 500)
        response = client.put(f'/api/pages/{page_id}', json={
            'content': long_content,
        })

        assert response.status_code == 200
        data = response.get_json()
        # Reading duration should be recalculated
        assert data['reading_duration'] > old_reading_duration

    def test_delete_page(self, client):
        """Test deleting a page."""
        # Capture
        capture_response = client.post('/api/pages/capture', json={
            'url': 'https://example.com/test',
            'title': 'Test',
            'content': 'Content.',
        })
        page_id = capture_response.get_json()['id']

        # Delete
        response = client.delete(f'/api/pages/{page_id}')

        assert response.status_code == 200

        # Verify it's deleted
        get_response = client.get(f'/api/pages/{page_id}')
        assert get_response.status_code == 404

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get('/api/health')

        assert response.status_code == 200
        assert response.get_json()['status'] == 'healthy'
