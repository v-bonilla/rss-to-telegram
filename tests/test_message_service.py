import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from rss_to_telegram.message_service import MessageService
from rss_to_telegram.models import Message
from rss_to_telegram.sources.base import MessageSource


class MockSource(MessageSource):
    def __init__(self, poll_interval=60):
        super().__init__(poll_interval)
        self.poll = AsyncMock()
        
    async def get_latest_posts(self):
        return []


@pytest.fixture
def mock_message():
    return Message(
        id="test_id",
        link="https://example.com",
        published="2024-06-01",
        title="Test Title",
        author="Test Author",
        content="Test Content"
    )


@pytest.fixture
def mock_sender():
    sender = MagicMock()
    sender.send_message = AsyncMock()
    return sender


@pytest.fixture
def mock_source():
    return MockSource()


@pytest.mark.asyncio
async def test_register_source():
    # Arrange
    service = MessageService()
    source = MockSource()
    
    # Act
    service.register_source(source)
    
    # Assert
    assert source in service._sources


@pytest.mark.asyncio
async def test_register_sender():
    # Arrange
    service = MessageService()
    sender = MagicMock()
    
    # Act
    service.register_sender(sender)
    
    # Assert
    assert sender in service._senders


@pytest.mark.asyncio
async def test_poll_sources(mock_source, mock_message, mock_sender):
    # Arrange
    service = MessageService()
    service.register_source(mock_source)
    service.register_sender(mock_sender)
    
    # Configure the mock source to return a message when polled
    mock_source.poll.return_value = [mock_message]
    
    # Act
    await service._poll_sources()
    
    # Assert
    mock_source.poll.assert_called_once()
    mock_sender.send_message.assert_called_once_with(mock_message)


@pytest.mark.asyncio
async def test_poll_sources_multiple_senders(mock_source, mock_message):
    # Arrange
    service = MessageService()
    sender1 = MagicMock()
    sender1.send_message = AsyncMock()
    sender2 = MagicMock()
    sender2.send_message = AsyncMock()
    
    service.register_source(mock_source)
    service.register_sender(sender1)
    service.register_sender(sender2)
    
    # Configure the mock source to return a message when polled
    mock_source.poll.return_value = [mock_message]
    
    # Act
    await service._poll_sources()
    
    # Assert
    mock_source.poll.assert_called_once()
    sender1.send_message.assert_called_once_with(mock_message)
    sender2.send_message.assert_called_once_with(mock_message)


@pytest.mark.asyncio
async def test_poll_sources_no_messages(mock_source, mock_sender):
    # Arrange
    service = MessageService()
    service.register_source(mock_source)
    service.register_sender(mock_sender)
    
    # Configure the mock source to return no messages when polled
    mock_source.poll.return_value = []
    
    # Act
    await service._poll_sources()
    
    # Assert
    mock_source.poll.assert_called_once()
    mock_sender.send_message.assert_not_called()


@pytest.mark.asyncio
async def test_start_stop_service():
    # Arrange
    with patch('asyncio.create_task') as mock_create_task:
        mock_task = MagicMock()
        mock_create_task.return_value = mock_task
        
        service = MessageService()
        
        # Act
        service.start()
        
        # Assert
        mock_create_task.assert_called_once()
        assert service._running is True
        
        # Act
        service.stop()
        
        # Assert
        mock_task.cancel.assert_called_once()
        assert service._running is False 