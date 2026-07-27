from datetime import datetime
from app import db


class Page(db.Model):
    __tablename__ = "pages"

    id = db.Column(db.Integer, primary_key=True)
    url = db.Column(db.String(2048), unique=True, nullable=False, index=True)
    title = db.Column(db.String(256), nullable=True)
    summary = db.Column(db.Text, nullable=True)
    keywords = db.Column(db.String(1024), nullable=True)
    topics = db.Column(db.String(1024), nullable=True)
    entities = db.Column(db.String(1024), nullable=True)
    reading_duration = db.Column(db.Integer, nullable=True)
    visit_count = db.Column(db.Integer, default=0)
    notes = db.Column(db.Text, nullable=True)
    highlights = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "url": self.url,
            "title": self.title,
            "summary": self.summary,
            "keywords": self.keywords,
            "topics": self.topics,
            "entities": self.entities,
            "reading_duration": self.reading_duration,
            "visit_count": self.visit_count,
            "notes": self.notes,
            "highlights": self.highlights,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
