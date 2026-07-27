from flask import Blueprint, request, jsonify
from pydantic import ValidationError
from app import db
from app.models import Page
from app.schemas import PageCaptureRequest, PageResponse, PageQueryResponse
from app.metadata_extractor import MetadataExtractor

api_bp = Blueprint('api', __name__, url_prefix='/api')


@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({'status': 'healthy'}), 200


@api_bp.route('/pages/capture', methods=['POST'])
def capture_page():
    """Capture a page with URL, title, and content. Extracts and stores metadata."""
    try:
        data = request.get_json()
        capture_req = PageCaptureRequest(**data)
    except (ValidationError, ValueError) as e:
        return jsonify({'error': 'Invalid request', 'details': str(e)}), 400

    # Check if page with this URL already exists
    existing_page = Page.query.filter_by(url=capture_req.url).first()

    if existing_page:
        # Update existing page with new content and re-extract metadata
        existing_page.visit_count += 1
        existing_page.title = capture_req.title or existing_page.title
        existing_page.content = capture_req.content
        existing_page.notes = capture_req.notes or existing_page.notes

        # Re-extract metadata from new content
        metadata = MetadataExtractor.extract_all(capture_req.content, capture_req.title)
        existing_page.summary = metadata['summary']
        existing_page.keywords = metadata['keywords']
        existing_page.topics = metadata['topics']
        existing_page.entities = metadata['entities']
        existing_page.reading_duration = metadata['reading_duration']

        # Update highlights if provided
        if capture_req.highlights:
            existing_page.highlights = capture_req.highlights

        db.session.commit()
        page = existing_page
    else:
        # Create new page
        metadata = MetadataExtractor.extract_all(capture_req.content, capture_req.title)

        page = Page(
            url=capture_req.url,
            title=capture_req.title,
            content=capture_req.content,
            summary=metadata['summary'],
            keywords=metadata['keywords'],
            topics=metadata['topics'],
            entities=metadata['entities'],
            reading_duration=metadata['reading_duration'],
            notes=capture_req.notes,
            highlights=capture_req.highlights,
        )

        db.session.add(page)
        db.session.commit()

    return jsonify(page.to_dict()), 201


@api_bp.route('/pages/<int:page_id>', methods=['GET'])
def get_page(page_id):
    """Get a page by ID."""
    page = Page.query.get(page_id)
    if not page:
        return jsonify({'error': 'Page not found'}), 404

    return jsonify(page.to_dict()), 200


@api_bp.route('/pages', methods=['GET'])
def list_pages():
    """List all pages with pagination and filtering."""
    offset = request.args.get('offset', 0, type=int)
    limit = request.args.get('limit', 10, type=int)

    # Clamp limit to prevent abuse
    limit = min(limit, 100)

    query = Page.query

    # Optional filters by keyword, topic, or entity
    keyword = request.args.get('keyword')
    if keyword:
        # Search in keywords JSON array
        query = query.filter(Page.keywords.contains([keyword]))

    topic = request.args.get('topic')
    if topic:
        query = query.filter(Page.topics.contains([topic]))

    entity = request.args.get('entity')
    if entity:
        query = query.filter(Page.entities.contains([entity]))

    total = query.count()
    pages = query.offset(offset).limit(limit).all()

    return jsonify({
        'pages': [p.to_dict() for p in pages],
        'total': total,
        'offset': offset,
        'limit': limit,
    }), 200


@api_bp.route('/pages', methods=['POST'])
def create_page():
    """Create a page (alias for capture for backward compatibility)."""
    return capture_page()


@api_bp.route('/pages/<int:page_id>', methods=['PUT'])
def update_page(page_id):
    """Update a page's metadata."""
    page = Page.query.get(page_id)
    if not page:
        return jsonify({'error': 'Page not found'}), 404

    try:
        data = request.get_json()
    except ValueError:
        return jsonify({'error': 'Invalid JSON'}), 400

    # Allow partial updates
    if 'title' in data:
        page.title = data['title']
    if 'notes' in data:
        page.notes = data['notes']
    if 'highlights' in data:
        page.highlights = data['highlights']
    if 'content' in data:
        # Re-extract metadata if content is updated
        page.content = data['content']
        metadata = MetadataExtractor.extract_all(page.content, page.title)
        page.summary = metadata['summary']
        page.keywords = metadata['keywords']
        page.topics = metadata['topics']
        page.entities = metadata['entities']
        page.reading_duration = metadata['reading_duration']

    db.session.commit()
    return jsonify(page.to_dict()), 200


@api_bp.route('/pages/<int:page_id>', methods=['DELETE'])
def delete_page(page_id):
    """Delete a page."""
    page = Page.query.get(page_id)
    if not page:
        return jsonify({'error': 'Page not found'}), 404

    db.session.delete(page)
    db.session.commit()
    return jsonify({'message': 'Page deleted'}), 200


@api_bp.route('/pages/search', methods=['GET'])
def search_pages():
    """Search pages by keywords, topics, or entities."""
    query = Page.query

    # Search in URL or title
    search_term = request.args.get('q')
    if search_term:
        search_term = f'%{search_term}%'
        query = query.filter(
            (Page.url.ilike(search_term)) | (Page.title.ilike(search_term))
        )

    offset = request.args.get('offset', 0, type=int)
    limit = request.args.get('limit', 10, type=int)
    limit = min(limit, 100)

    total = query.count()
    pages = query.offset(offset).limit(limit).all()

    return jsonify({
        'pages': [p.to_dict() for p in pages],
        'total': total,
        'offset': offset,
        'limit': limit,
    }), 200
