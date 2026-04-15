import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime, timedelta
from rss_to_telegram.sources.truth_social import TruthSocialSource
from rss_to_telegram.models import Message


@pytest.fixture
def mock_truth_user():
    user = MagicMock()
    user.id = "user123"
    user.display_name = "Test User"
    return user


@pytest.fixture
def mock_truth_post():
    post = MagicMock()
    post.id = "post123"
    post.created_at = "2024-06-07T12:34:56Z"
    post.content = "This is a test post"
    return post


@pytest.fixture
def mock_truth_client():
    client = MagicMock()
    return client


@pytest.mark.asyncio
async def test_get_latest_posts(mock_truth_client, mock_truth_post, mock_truth_user):
    # Arrange
    with patch('rss_to_telegram.sources.truth_social.Api', return_value=mock_truth_client):
        source = TruthSocialSource(
            username="testuser",
            poll_interval=60,
        )
        
        # Mock the client methods
        mock_truth_client.lookup.return_value = mock_truth_user
        mock_truth_client.pull_statuses.return_value = [mock_truth_post]
        
        # Act
        messages = await source.get_latest_posts()
        
        # Assert
        mock_truth_client.lookup.assert_called_once_with(user_handle="testuser")
        mock_truth_client.pull_statuses.assert_called_once()
        args, kwargs = mock_truth_client.pull_statuses.call_args
        assert kwargs["account_id"] == "user123"
        assert len(messages) == 1
        assert isinstance(messages[0], Message)
        assert messages[0].id == "post123"
        assert messages[0].author == "Test User (@testuser)"
        assert messages[0].content == "This is a test post"
        assert messages[0].link == "https://truthsocial.com/users/testuser/statuses/post123"


@pytest.mark.asyncio
async def test_get_latest_posts_no_posts(mock_truth_client, mock_truth_user):
    # Arrange
    with patch('rss_to_telegram.sources.truth_social.Api', return_value=mock_truth_client):
        source = TruthSocialSource(
            username="testuser",
            poll_interval=60,
        )
        
        # Mock the client methods
        mock_truth_client.lookup.return_value = mock_truth_user
        mock_truth_client.pull_statuses.return_value = []
        
        # Act
        messages = await source.get_latest_posts()
        
        # Assert
        assert len(messages) == 0


@pytest.mark.asyncio
async def test_poll(mock_truth_client, mock_truth_post):
    # Arrange
    with patch('rss_to_telegram.sources.truth_social.Api', return_value=mock_truth_client):
        source = TruthSocialSource(
            username="testuser",
            poll_interval=60,
        )
        
        # Mock get_latest_posts to return a list with one message
        mock_message = Message(
            id="post123",
            link="https://truthsocial.com/users/testuser/posts/123456789",
            published="2024-06-07T12:34:56Z",
            title="",
            author="Test User (@testuser)",
            content="This is a test post"
        )
        
        source.get_latest_posts = AsyncMock(return_value=[mock_message])
        # Setting last_post_id to something other than None to avoid the "first run" case
        source._last_post_id = "old_post_id"
        
        # Act
        new_messages = await source.poll()
        
        # Assert
        source.get_latest_posts.assert_called_once()
        assert len(new_messages) == 1
        assert new_messages[0].id == "post123"
        assert source._last_post_id == "post123"


@pytest.mark.asyncio
async def test_poll_with_existing_last_post(mock_truth_client, mock_truth_post):
    # Arrange
    with patch('rss_to_telegram.sources.truth_social.Api', return_value=mock_truth_client):
        source = TruthSocialSource(
            username="testuser",
            poll_interval=60,
        )
        
        # Mock get_latest_posts to return a list with one message
        mock_message1 = Message(
            id="post123",
            link="https://truthsocial.com/users/testuser/posts/123456789",
            published="2024-06-07T12:34:56Z",
            title="",
            author="Test User (@testuser)",
            content="This is a test post"
        )
        
        mock_message2 = Message(
            id="post456",
            link="https://truthsocial.com/users/testuser/posts/987654321",
            published="2024-06-07T13:34:56Z",
            title="",
            author="Test User (@testuser)",
            content="This is a newer test post"
        )
        
        source.get_latest_posts = AsyncMock(return_value=[mock_message2, mock_message1])
        source._last_post_id = "post123"
        
        # Act
        new_messages = await source.poll()
        
        # Assert
        assert len(new_messages) == 1
        assert new_messages[0].id == "post456"
        assert source._last_post_id == "post456" 