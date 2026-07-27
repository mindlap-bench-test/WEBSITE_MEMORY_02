from app import db
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSON
import json


class Page(db.Model):
    __tablename__ = 'pages'

    id = db.Column(db.Integer, primary_key=True)
    url = db.Column(db.String(2048), unique=True, nullable=False, index=True)
    title = db.Column(db.String(512), nullable=True)
    content = db.Column(db.Text, nullable=True)

    summary = db.Column(db.Text, nullable=True)
    keywords = db.Column(db.JSON, nullable=True)  # List of keywords
    topics = db.Column(db.JSON, nullable=True)    # List of topics
    entities = db.Column(db.JSON, nullable=True)  # List of named entities
    reading_duration = db.Column(db.Integer, nullable=True)  # In seconds

    visit_count = db.Column(db.Integer, default=1)
    notes = db.Column(db.Text, nullable=True)
    highlights = db.Column(db.JSON, nullable=True)  # List of highlighted text segments

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'url': self.url,
            'title': self.title,
            'content': self.content,
            'summary': self.summary,
            'keywords': self.keywords,
            'topics': self.topics,
            'entities': self.entities,
            'reading_duration': self.reading_duration,
            'visit_count': self.visit_count,
            'notes': self.notes,
            'highlights': self.highlights,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
        }
