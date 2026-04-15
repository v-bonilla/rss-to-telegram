import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from rss_to_telegram.sources.rss import RSSSource
from rss_to_telegram.models import Message


@pytest.fixture
def mock_feed_entry():
    entry = MagicMock()
    entry.id = "entry123"
    entry.link = "https://example.com/entry123"
    # Ensure get() returns the correct values for these attributes
    entry.get.side_effect = lambda key, default="": {
        "published": "2024-06-07T12:34:56Z",
        "title": "Test Entry",
        "author": "Test Author",
        "summary": "<p>This is a test entry</p>"
    }.get(key, default)
    return entry


@pytest.fixture
def mock_feed():
    feed = MagicMock()
    return feed


@pytest.mark.asyncio
async def test_get_latest_entries(mock_feed_entry):
    # Arrange
    with patch('feedparser.parse') as mock_parse:
        mock_parse.return_value = MagicMock(entries=[mock_feed_entry])
        
        source = RSSSource(
            feed_urls=["https://example.com/feed.rss"],
            poll_interval=60
        )
        
        # Act
        messages = await source.get_latest_posts()
        
        # Assert
        mock_parse.assert_called_once_with("https://example.com/feed.rss")
        assert len(messages) == 1
        assert isinstance(messages[0], Message)
        assert messages[0].id == "entry123"
        assert messages[0].link == "https://example.com/entry123"
        assert messages[0].published == "2024-06-07T12:34:56Z"
        assert messages[0].title == "Test Entry"
        assert messages[0].author == "Test Author"
        assert messages[0].content == "<p>This is a test entry</p>"


@pytest.mark.asyncio
async def test_get_latest_entries_no_entries():
    # Arrange
    with patch('feedparser.parse') as mock_parse:
        mock_parse.return_value = MagicMock(entries=[])
        
        source = RSSSource(
            feed_urls=["https://example.com/feed.rss"],
            poll_interval=60
        )
        
        # Act
        messages = await source.get_latest_posts()
        
        # Assert
        assert len(messages) == 0


@pytest.mark.asyncio
async def test_get_latest_entries_multiple_feeds(mock_feed_entry):
    # Arrange
    with patch('feedparser.parse') as mock_parse:
        mock_parse.side_effect = [
            MagicMock(entries=[mock_feed_entry]),
            MagicMock(entries=[])
        ]
        
        source = RSSSource(
            feed_urls=[
                "https://example.com/feed1.rss",
                "https://example.com/feed2.rss"
            ],
            poll_interval=60
        )
        
        # Act
        messages = await source.get_latest_posts()
        
        # Assert
        assert mock_parse.call_count == 2
        assert len(messages) == 1


@pytest.mark.asyncio
async def test_poll_with_new_entries():
    # Arrange
    source = RSSSource(
        feed_urls=["https://example.com/feed.rss"],
        poll_interval=60
    )
    
    # Create mock messages
    mock_message1 = Message(
        id="entry1",
        link="https://example.com/entry1",
        published="2024-06-07T12:34:56Z",
        title="Test Entry 1",
        author="Test Author",
        content="This is test entry 1"
    )
    
    mock_message2 = Message(
        id="entry2",
        link="https://example.com/entry2",
        published="2024-06-07T13:34:56Z",
        title="Test Entry 2", 
        author="Test Author",
        content="This is test entry 2"
    )
    
    # Mock get_latest_posts to return the messages
    source.get_latest_posts = AsyncMock(return_value=[mock_message2, mock_message1])
    
    # Set the last processed entry id
    source._processed_entries = {"entry1"}
    
    # Act
    new_messages = await source.poll()
    
    # Assert
    assert len(new_messages) == 1
    assert new_messages[0].id == "entry2"
    assert "entry1" in source._processed_entries
    assert "entry2" in source._processed_entries


@pytest.mark.asyncio
async def test_poll_with_no_new_entries():
    # Arrange
    source = RSSSource(
        feed_urls=["https://example.com/feed.rss"],
        poll_interval=60
    )
    
    # Create mock message
    mock_message = Message(
        id="entry1",
        link="https://example.com/entry1",
        published="2024-06-07T12:34:56Z",
        title="Test Entry 1",
        author="Test Author",
        content="This is test entry 1"
    )
    
    # Mock get_latest_posts to return the message
    source.get_latest_posts = AsyncMock(return_value=[mock_message])
    
    # Set the last processed entry id
    source._processed_entries = {"entry1"}
    
    # Act
    new_messages = await source.poll()
    
    # Assert
    assert len(new_messages) == 0
    assert "entry1" in source._processed_entries 