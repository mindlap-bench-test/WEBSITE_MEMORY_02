# WEBSITE_MEMORY_02

Page capture and metadata extraction service for storing visited pages with full metadata extraction.

## Features

- **Page Capture**: API endpoint to capture pages with URL, title, and content
- **Metadata Extraction**: Automatic extraction of:
  - Summary (first meaningful sentences)
  - Keywords (frequency-based)
  - Topics (pattern-based classification)
  - Named Entities (capitalized terms)
  - Reading Duration (estimated time in seconds)
- **Notes & Highlights**: Store user notes and highlighted text segments
- **Page Retrieval**: Full CRUD operations on captured pages
- **Query & Search**: Query pages by metadata, search by URL/title

## Setup

### Prerequisites
- Python 3.8+
- pip

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Or with development tools
pip install -r requirements-dev.txt
```

### Environment Configuration

Copy `.env.example` to `.env` and update as needed:
```bash
cp .env.example .env
```

## Running the Application

```bash
# Using Python directly
python run.py

# Or using make
make run
```

The API will start on `http://localhost:5000`

## API Endpoints

### Health Check
```
GET /api/health
```
Returns status of the API server.

### Capture Page
```
POST /api/pages/capture
```
Capture a new page or update existing one with automatic metadata extraction.

**Request Body:**
```json
{
  "url": "https://example.com/article",
  "title": "Article Title",
  "content": "Full page content here...",
  "notes": "Optional user notes",
  "highlights": ["highlighted text 1", "highlighted text 2"]
}
```

**Response:**
```json
{
  "id": 1,
  "url": "https://example.com/article",
  "title": "Article Title",
  "content": "Full page content here...",
  "summary": "Article Title. Full page content here...",
  "keywords": ["content", "article", "example"],
  "topics": ["General"],
  "entities": ["Article"],
  "reading_duration": 120,
  "visit_count": 1,
  "notes": "Optional user notes",
  "highlights": ["highlighted text 1", "highlighted text 2"],
  "created_at": "2026-07-27T10:00:00",
  "updated_at": "2026-07-27T10:00:00"
}
```

### Get Page
```
GET /api/pages/<id>
```
Retrieve a specific page by ID.

### List Pages
```
GET /api/pages?offset=0&limit=10&keyword=python&topic=Tutorial&entity=Google
```
List all pages with pagination and optional filtering.

**Query Parameters:**
- `offset`: Starting position (default: 0)
- `limit`: Number of results (default: 10, max: 100)
- `keyword`: Filter by keyword (optional)
- `topic`: Filter by topic (optional)
- `entity`: Filter by entity (optional)

### Search Pages
```
GET /api/pages/search?q=search+term&offset=0&limit=10
```
Search pages by URL or title.

**Query Parameters:**
- `q`: Search term
- `offset`: Starting position (default: 0)
- `limit`: Number of results (default: 10, max: 100)

### Update Page
```
PUT /api/pages/<id>
```
Update page metadata, content, notes, or highlights. Updating content re-extracts metadata.

**Request Body (all fields optional):**
```json
{
  "title": "Updated Title",
  "content": "Updated content",
  "notes": "Updated notes",
  "highlights": ["new highlight"]
}
```

### Delete Page
```
DELETE /api/pages/<id>
```
Delete a captured page.

## Database Schema

### Pages Table
- `id` (Integer, Primary Key)
- `url` (String, Unique Index)
- `title` (String, nullable)
- `content` (Text, nullable)
- `summary` (Text, nullable)
- `keywords` (JSON, nullable)
- `topics` (JSON, nullable)
- `entities` (JSON, nullable)
- `reading_duration` (Integer, nullable)
- `visit_count` (Integer, default: 1)
- `notes` (Text, nullable)
- `highlights` (JSON, nullable)
- `created_at` (DateTime)
- `updated_at` (DateTime)

## Testing

```bash
# Run all tests
make test

# Run specific test suite
make test-capture
make test-metadata

# Or directly with pytest
pytest -v
pytest tests/test_page_capture.py
pytest tests/test_metadata_extractor.py
```

## Development

### Code Quality

```bash
# Format code
make format

# Lint code
make lint

# Clean artifacts
make clean
```

## Metadata Extraction Details

### Summary
Extracts the first meaningful sentences up to 200 characters as a page summary.

### Keywords
Uses frequency analysis with stopword filtering to identify the 10 most relevant keywords.

### Topics
Pattern-based detection for common content types:
- Tutorial/Guide
- News/Updates
- Analysis/Review
- Research/Study
- Technology/Programming
- General (default)

### Entities
Identifies capitalized terms (basic named entity recognition without ML library).

### Reading Duration
Estimates reading time based on word count at ~200 words per minute.

## Architecture

- **Framework**: Flask with SQLAlchemy ORM
- **Database**: SQLite (development) or configurable via `DATABASE_URL`
- **Validation**: Pydantic models for request/response schemas
- **Testing**: pytest with fixtures for integration testing

## Implementation Notes

### Duplicate URL Handling
When capturing the same URL multiple times:
- The existing page is updated with new content
- `visit_count` is incremented
- Metadata is re-extracted from the new content
- Title, notes, and highlights are updated if provided

### Queryability
All metadata fields (keywords, topics, entities) are stored as JSON and can be queried:
- Filter by specific keyword: `GET /api/pages?keyword=python`
- Filter by topic: `GET /api/pages?topic=Tutorial`
- Filter by entity: `GET /api/pages?entity=Google`

## Future Enhancements (Out of Scope)

- Full-text search capabilities
- Page collections and organization
- Web UI for browsing and managing captured pages
