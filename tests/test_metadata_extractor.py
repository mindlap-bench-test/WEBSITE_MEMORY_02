import pytest
from app.metadata_extractor import MetadataExtractor


class TestSummaryExtraction:
    """Test summary extraction."""

    def test_extract_summary_basic(self):
        """Test extracting summary from simple content."""
        content = 'First sentence here. Second sentence with more info. Third sentence.'
        summary = MetadataExtractor.extract_summary(content)

        assert summary is not None
        assert 'First sentence' in summary
        assert len(summary) <= 200

    def test_extract_summary_empty_content(self):
        """Test summary extraction with empty content."""
        summary = MetadataExtractor.extract_summary('')

        assert summary is None

    def test_extract_summary_respects_max_length(self):
        """Test that summary respects max length."""
        content = 'A' * 300 + '. ' + 'B' * 300
        summary = MetadataExtractor.extract_summary(content, max_length=100)

        assert len(summary) <= 100


class TestKeywordExtraction:
    """Test keyword extraction."""

    def test_extract_keywords_basic(self):
        """Test extracting keywords from content."""
        content = 'Python is great. I love Python. Python programming is fun. JavaScript is cool.'
        keywords = MetadataExtractor.extract_keywords(content)

        assert len(keywords) > 0
        assert 'python' in keywords
        assert 'javascript' in keywords

    def test_extract_keywords_empty_content(self):
        """Test keyword extraction with empty content."""
        keywords = MetadataExtractor.extract_keywords('')

        assert keywords == []

    def test_extract_keywords_respects_count(self):
        """Test that keyword count is limited."""
        content = ' '.join(['word'] * 100)
        keywords = MetadataExtractor.extract_keywords(content, count=5)

        assert len(keywords) <= 5

    def test_extract_keywords_filters_stopwords(self):
        """Test that stopwords are filtered."""
        content = 'the the the word word other'
        keywords = MetadataExtractor.extract_keywords(content)

        # 'the' should be filtered as stopword
        assert 'the' not in keywords


class TestTopicExtraction:
    """Test topic extraction."""

    def test_extract_topics_tutorial(self):
        """Test detecting tutorial topic."""
        content = 'This is a tutorial on Python programming.'
        topics = MetadataExtractor.extract_topics(content)

        assert 'Tutorial' in topics

    def test_extract_topics_news(self):
        """Test detecting news topic."""
        content = 'Breaking news: new Python version released.'
        topics = MetadataExtractor.extract_topics(content)

        assert 'News' in topics

    def test_extract_topics_research(self):
        """Test detecting research topic."""
        content = 'Our research shows that data indicates...'
        topics = MetadataExtractor.extract_topics(content)

        assert 'Research' in topics

    def test_extract_topics_technology(self):
        """Test detecting technology topic."""
        content = 'How to write API code for your application.'
        topics = MetadataExtractor.extract_topics(content)

        assert 'Technology' in topics

    def test_extract_topics_default(self):
        """Test default topic when no pattern matches."""
        content = 'Just some random content.'
        topics = MetadataExtractor.extract_topics(content)

        assert 'General' in topics


class TestEntityExtraction:
    """Test entity extraction."""

    def test_extract_entities_basic(self):
        """Test extracting named entities."""
        content = 'John Smith works at Google. Sarah Johnson is from Facebook.'
        entities = MetadataExtractor.extract_entities(content)

        assert len(entities) > 0
        assert 'Google' in entities or 'Facebook' in entities

    def test_extract_entities_empty_content(self):
        """Test entity extraction with empty content."""
        entities = MetadataExtractor.extract_entities('')

        assert entities == []

    def test_extract_entities_limited(self):
        """Test that entity count is limited."""
        content = ' '.join([f'Entity{i}' for i in range(20)])
        entities = MetadataExtractor.extract_entities(content)

        assert len(entities) <= 10


class TestReadingDuration:
    """Test reading duration calculation."""

    def test_calculate_reading_duration_short(self):
        """Test reading duration for short content."""
        content = ' '.join(['word'] * 50)  # 50 words
        duration = MetadataExtractor.calculate_reading_duration(content)

        # Should be at least 60 seconds (1 minute minimum)
        assert duration >= 60

    def test_calculate_reading_duration_long(self):
        """Test reading duration for long content."""
        content = ' '.join(['word'] * 500)  # 500 words
        duration = MetadataExtractor.calculate_reading_duration(content)

        # Should be approximately 2.5 minutes = 150 seconds
        assert duration >= 120

    def test_calculate_reading_duration_empty(self):
        """Test reading duration for empty content."""
        duration = MetadataExtractor.calculate_reading_duration('')

        assert duration == 0


class TestExtractAll:
    """Test extracting all metadata at once."""

    def test_extract_all_returns_all_fields(self):
        """Test that extract_all returns all required fields."""
        content = 'This is a tutorial on Python programming. Python is great for web development.'
        metadata = MetadataExtractor.extract_all(content, title='Python Guide')

        assert 'summary' in metadata
        assert 'keywords' in metadata
        assert 'topics' in metadata
        assert 'entities' in metadata
        assert 'reading_duration' in metadata

        assert metadata['summary'] is not None
        assert isinstance(metadata['keywords'], list)
        assert isinstance(metadata['topics'], list)
        assert isinstance(metadata['entities'], list)
        assert isinstance(metadata['reading_duration'], int)

    def test_extract_all_with_real_article_content(self):
        """Test with realistic article content."""
        content = '''
        Artificial Intelligence is transforming industries. Machine learning models can now
        solve complex problems that were previously thought impossible. Deep learning, a subset
        of machine learning, has revolutionized computer vision and natural language processing.
        Companies like OpenAI, DeepMind, and Google are leading the AI revolution. This research
        shows promising results for future applications.
        '''
        metadata = MetadataExtractor.extract_all(content)

        # Verify all fields are populated
        assert metadata['summary']
        assert len(metadata['keywords']) > 0
        assert len(metadata['topics']) > 0
        assert metadata['reading_duration'] > 0
