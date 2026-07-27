import pytest
from app import create_app, db
from app.models import Page


@pytest.fixture
def app():
    app = create_app("testing")
    with app.app_context():
        yield app


@pytest.fixture
def client(app):
    return app.test_client()


def test_page_creation(app):
    with app.app_context():
        page = Page(
            url="https://example.com",
            title="Example",
            summary="An example page",
            keywords="example, test",
            topics="testing",
            entities="Example Inc",
            reading_duration=5,
            visit_count=1,
        )
        db.session.add(page)
        db.session.commit()

        retrieved = Page.query.filter_by(url="https://example.com").first()
        assert retrieved is not None
        assert retrieved.title == "Example"
        assert retrieved.visit_count == 1


def test_page_to_dict(app):
    with app.app_context():
        page = Page(
            url="https://example.com",
            title="Example",
            summary="An example page",
            keywords="example, test",
            topics="testing",
            reading_duration=5,
            visit_count=1,
        )

        page_dict = page.to_dict()
        assert page_dict["url"] == "https://example.com"
        assert page_dict["title"] == "Example"
        assert page_dict["visit_count"] == 1
        assert "created_at" in page_dict
        assert "updated_at" in page_dict
