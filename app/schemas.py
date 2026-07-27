from pydantic import BaseModel
from typing import Optional


class PageCreateRequest(BaseModel):
    url: str
    title: Optional[str] = None
    summary: Optional[str] = None
    keywords: Optional[str] = None
    topics: Optional[str] = None
    entities: Optional[str] = None
    reading_duration: Optional[int] = None
    notes: Optional[str] = None
    highlights: Optional[str] = None


class PageUpdateRequest(BaseModel):
    title: Optional[str] = None
    summary: Optional[str] = None
    keywords: Optional[str] = None
    topics: Optional[str] = None
    entities: Optional[str] = None
    reading_duration: Optional[int] = None
    visit_count: Optional[int] = None
    notes: Optional[str] = None
    highlights: Optional[str] = None


class PageResponse(BaseModel):
    id: int
    url: str
    title: Optional[str]
    summary: Optional[str]
    keywords: Optional[str]
    topics: Optional[str]
    entities: Optional[str]
    reading_duration: Optional[int]
    visit_count: int
    notes: Optional[str]
    highlights: Optional[str]
    created_at: Optional[str]
    updated_at: Optional[str]


class SearchRequest(BaseModel):
    query: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    domain: Optional[str] = None
    topics: Optional[str] = None
    limit: int = 50
    offset: int = 0


class SearchResponse(BaseModel):
    data: list[PageResponse]
    total: int
    limit: int
    offset: int
