from pydantic import BaseModel, HttpUrl
from typing import List, Optional
from datetime import datetime


class PageCaptureRequest(BaseModel):
    """Request schema for capturing a page."""
    url: str
    title: Optional[str] = None
    content: str
    notes: Optional[str] = None
    highlights: Optional[List[str]] = None


class PageResponse(BaseModel):
    """Response schema for a page."""
    id: int
    url: str
    title: Optional[str]
    content: Optional[str]
    summary: Optional[str]
    keywords: Optional[List[str]]
    topics: Optional[List[str]]
    entities: Optional[List[str]]
    reading_duration: Optional[int]
    visit_count: int
    notes: Optional[str]
    highlights: Optional[List[str]]
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class PageQueryResponse(BaseModel):
    """Response schema for page queries."""
    pages: List[PageResponse]
    total: int
    offset: int
    limit: int
