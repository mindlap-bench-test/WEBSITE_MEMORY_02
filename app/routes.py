from flask import Blueprint, jsonify, request
from app import db
from app.models import Page
from app.schemas import PageCreateRequest, PageUpdateRequest
from app.search import search_pages

pages_bp = Blueprint("pages", __name__, url_prefix="/api/pages")


@pages_bp.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


@pages_bp.route("", methods=["GET"])
def list_pages():
    limit = request.args.get("limit", default=50, type=int)
    offset = request.args.get("offset", default=0, type=int)

    pages = Page.query.limit(limit).offset(offset).all()
    total = Page.query.count()

    return jsonify({
        "data": [page.to_dict() for page in pages],
        "total": total,
        "limit": limit,
        "offset": offset,
    }), 200


@pages_bp.route("/<int:page_id>", methods=["GET"])
def get_page(page_id):
    page = Page.query.get(page_id)
    if not page:
        return jsonify({"error": "Page not found"}), 404

    return jsonify(page.to_dict()), 200


@pages_bp.route("", methods=["POST"])
def create_page():
    data = request.get_json()

    try:
        req = PageCreateRequest(**data)
    except Exception as e:
        return jsonify({"error": str(e)}), 400

    existing_page = Page.query.filter_by(url=req.url).first()
    if existing_page:
        existing_page.visit_count += 1
        db.session.commit()
        return jsonify(existing_page.to_dict()), 200

    page = Page(
        url=req.url,
        title=req.title,
        summary=req.summary,
        keywords=req.keywords,
        topics=req.topics,
        entities=req.entities,
        reading_duration=req.reading_duration,
        visit_count=1,
        notes=req.notes,
        highlights=req.highlights,
    )

    db.session.add(page)
    db.session.commit()

    return jsonify(page.to_dict()), 201


@pages_bp.route("/<int:page_id>", methods=["PUT"])
def update_page(page_id):
    page = Page.query.get(page_id)
    if not page:
        return jsonify({"error": "Page not found"}), 404

    data = request.get_json()

    try:
        req = PageUpdateRequest(**data)
    except Exception as e:
        return jsonify({"error": str(e)}), 400

    if req.title is not None:
        page.title = req.title
    if req.summary is not None:
        page.summary = req.summary
    if req.keywords is not None:
        page.keywords = req.keywords
    if req.topics is not None:
        page.topics = req.topics
    if req.entities is not None:
        page.entities = req.entities
    if req.reading_duration is not None:
        page.reading_duration = req.reading_duration
    if req.visit_count is not None:
        page.visit_count = req.visit_count
    if req.notes is not None:
        page.notes = req.notes
    if req.highlights is not None:
        page.highlights = req.highlights

    db.session.commit()

    return jsonify(page.to_dict()), 200


@pages_bp.route("/<int:page_id>", methods=["DELETE"])
def delete_page(page_id):
    page = Page.query.get(page_id)
    if not page:
        return jsonify({"error": "Page not found"}), 404

    db.session.delete(page)
    db.session.commit()

    return jsonify({"message": "Page deleted"}), 200


@pages_bp.route("/search", methods=["GET"])
def search():
    query = request.args.get("query", default=None, type=str)
    start_date = request.args.get("start_date", default=None, type=str)
    end_date = request.args.get("end_date", default=None, type=str)
    domain = request.args.get("domain", default=None, type=str)
    topics = request.args.get("topics", default=None, type=str)
    limit = request.args.get("limit", default=50, type=int)
    offset = request.args.get("offset", default=0, type=int)

    # Validate limit and offset
    limit = min(max(1, limit), 1000)
    offset = max(0, offset)

    try:
        results, total = search_pages(
            query=query,
            start_date=start_date,
            end_date=end_date,
            domain=domain,
            topics=topics,
            limit=limit,
            offset=offset,
        )

        return jsonify({
            "data": results,
            "total": total,
            "limit": limit,
            "offset": offset,
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400
