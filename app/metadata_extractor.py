import re
from typing import List, Dict, Optional


class MetadataExtractor:
    """Extract metadata from page content."""

    @staticmethod
    def extract_summary(content: str, max_length: int = 200) -> Optional[str]:
        """Extract first meaningful sentences as summary."""
        if not content:
            return None

        # Clean up whitespace and split into sentences
        text = content.strip()
        sentences = re.split(r'(?<=[.!?])\s+', text)

        summary = ''
        for sentence in sentences:
            if len(summary) + len(sentence) <= max_length:
                summary += sentence + ' '
            else:
                break

        return summary.strip() if summary else None

    @staticmethod
    def extract_keywords(content: str, count: int = 10) -> List[str]:
        """Extract keywords from content using simple frequency analysis."""
        if not content:
            return []

        # Convert to lowercase and extract words
        words = re.findall(r'\b[a-z]{3,}\b', content.lower())

        # Simple stopwords filter
        stopwords = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were', 'be', 'been',
            'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
            'should', 'could', 'may', 'might', 'can', 'this', 'that', 'these',
            'those', 'as', 'which', 'who', 'whom', 'what', 'where', 'when', 'why',
            'how', 'if', 'not', 'no', 'yes', 'all', 'each', 'every', 'both',
            'some', 'any', 'few', 'many', 'more', 'most', 'other', 'own', 'same',
            'such', 'than', 'too', 'very', 'just', 'only', 'also', 'so', 'its'
        }

        filtered_words = [w for w in words if w not in stopwords]

        # Count frequency
        word_freq = {}
        for word in filtered_words:
            word_freq[word] = word_freq.get(word, 0) + 1

        # Get top keywords
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, _ in sorted_words[:count]]

    @staticmethod
    def extract_topics(content: str) -> List[str]:
        """Extract topics based on common patterns."""
        if not content:
            return []

        topics = []

        # Look for common topic patterns
        if any(word in content.lower() for word in ['tutorial', 'guide', 'how-to', 'howto']):
            topics.append('Tutorial')
        if any(word in content.lower() for word in ['news', 'breaking', 'update', 'latest']):
            topics.append('News')
        if any(word in content.lower() for word in ['review', 'analysis', 'opinion', 'thought']):
            topics.append('Analysis')
        if any(word in content.lower() for word in ['research', 'study', 'data', 'statistics']):
            topics.append('Research')
        if any(word in content.lower() for word in ['code', 'programming', 'developer', 'api']):
            topics.append('Technology')

        return topics if topics else ['General']

    @staticmethod
    def extract_entities(content: str) -> List[str]:
        """Extract named entities (simplified without NLP library)."""
        if not content:
            return []

        entities = []

        # Look for capitalized words (basic entity detection)
        words = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', content)

        # Deduplicate and limit
        unique_entities = list(set(words))
        return unique_entities[:10]

    @staticmethod
    def calculate_reading_duration(content: str) -> int:
        """Calculate estimated reading duration in seconds."""
        if not content:
            return 0

        # Average reading speed: ~200 words per minute = ~3.3 words per second
        word_count = len(content.split())
        minutes = max(1, word_count // 200)
        return minutes * 60

    @staticmethod
    def extract_all(content: str, title: Optional[str] = None) -> Dict:
        """Extract all metadata from content."""
        return {
            'summary': MetadataExtractor.extract_summary(content),
            'keywords': MetadataExtractor.extract_keywords(content),
            'topics': MetadataExtractor.extract_topics(content),
            'entities': MetadataExtractor.extract_entities(content),
            'reading_duration': MetadataExtractor.calculate_reading_duration(content),
        }
