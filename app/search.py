from datetime import datetime
from typing import Optional, List
from sqlalchemy import or_
from app.models import Page


def extract_domain_from_url(url: str) -> str:
    """Extract domain from URL."""
    try:
        from urllib.parse import urlparse
        parsed = urlparse(url)
        domain = parsed.netloc.replace("www.", "")
        return domain.lower()
    except Exception:
        return ""


def tokenize_query(query: str) -> List[str]:
    """Tokenize search query into individual terms."""
    return [term.strip().lower() for term in query.split() if term.strip()]


def search_pages(
    query: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    domain: Optional[str] = None,
    topics: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[List[dict], int]:
    """
    Search pages with full-text, semantic, and metadata filtering.

    Args:
        query: Natural language search query
        start_date: ISO format date string (inclusive)
        end_date: ISO format date string (inclusive)
        domain: Domain filter
        topics: Topic filter (comma-separated)
        limit: Result limit
        offset: Result offset

    Returns:
        Tuple of (results, total_count)
    """
    filters = []

    # Text search across multiple fields
    if query:
        terms = tokenize_query(query)
        text_conditions = []

        for term in terms:
            # Search in title, summary, keywords, topics, entities, notes, highlights
            term_pattern = f"%{term}%"
            text_conditions.append(
                or_(
                    Page.title.ilike(term_pattern),
                    Page.summary.ilike(term_pattern),
                    Page.keywords.ilike(term_pattern),
                    Page.topics.ilike(term_pattern),
                    Page.entities.ilike(term_pattern),
                    Page.notes.ilike(term_pattern),
                    Page.highlights.ilike(term_pattern),
                )
            )

        if text_conditions:
            filters.append(or_(*text_conditions))

    # Date range filter
    if start_date:
        try:
            start_dt = datetime.fromisoformat(start_date.replace("Z", "+00:00"))
            filters.append(Page.created_at >= start_dt)
        except ValueError:
            pass

    if end_date:
        try:
            end_dt = datetime.fromisoformat(end_date.replace("Z", "+00:00"))
            # Include entire end date
            filters.append(Page.created_at <= end_dt.replace(hour=23, minute=59, second=59))
        except ValueError:
            pass

    # Domain filter (extracted from URL)
    if domain:
        domain_lower = domain.lower()
        filters.append(Page.url.ilike(f"%{domain_lower}%"))

    # Topic filter (match topics field)
    if topics:
        topic_list = [t.strip().lower() for t in topics.split(",") if t.strip()]
        topic_conditions = []
        for topic in topic_list:
            topic_conditions.append(Page.topics.ilike(f"%{topic}%"))
        if topic_conditions:
            filters.append(or_(*topic_conditions))

    # Build query
    query_obj = Page.query
    for filter_cond in filters:
        query_obj = query_obj.filter(filter_cond)

    # Count total results
    total = query_obj.count()

    # Get paginated results sorted by relevance
    # Prioritize by creation date (newer first)
    results = query_obj.order_by(Page.created_at.desc()).limit(limit).offset(offset).all()

    return [page.to_dict() for page in results], total


def search_by_keywords(
    keywords: List[str],
    limit: int = 50,
    offset: int = 0,
) -> tuple[List[dict], int]:
    """
    Search pages by a list of keywords.

    Args:
        keywords: List of keywords to search for
        limit: Result limit
        offset: Result offset

    Returns:
        Tuple of (results, total_count)
    """
    if not keywords:
        return [], 0

    conditions = []
    for keyword in keywords:
        keyword_pattern = f"%{keyword.lower()}%"
        conditions.append(
            or_(
                Page.keywords.ilike(keyword_pattern),
                Page.topics.ilike(keyword_pattern),
                Page.entities.ilike(keyword_pattern),
            )
        )

    query_obj = Page.query.filter(or_(*conditions))
    total = query_obj.count()
    results = query_obj.order_by(Page.created_at.desc()).limit(limit).offset(offset).all()

    return [page.to_dict() for page in results], total
