import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from rss_to_telegram.telegram_sender import TelegramSender
from rss_to_telegram.models import Message


@pytest.fixture
def telegram_sender():
    return TelegramSender(token="test_token", chat_id=12345)


@pytest.fixture
def message():
    return Message(
        id="test_id",
        link="https://example.com",
        published="2024-06-01",
        title="Test Title",
        author="Test Author",
        content="Test Content"
    )


@pytest.mark.asyncio
async def test_send_message(telegram_sender, message):
    # Arrange
    mock_bot = AsyncMock()
    mock_application = MagicMock()
    mock_application.bot = mock_bot
    
    with patch.object(telegram_sender, '_ensure_initialized', AsyncMock()) as mock_init:
        # Set the bot manually for the test
        telegram_sender._bot = mock_bot
        
        # Act
        await telegram_sender.send_message(message)
        
        # Assert
        mock_init.assert_called_once()
        mock_bot.send_message.assert_called_once()
        args, kwargs = mock_bot.send_message.call_args
        assert kwargs['chat_id'] == 12345
        assert "Test Title" in kwargs['text']
        assert "Test Author" in kwargs['text']
        assert "https://example.com" in kwargs['text']


@pytest.mark.asyncio
async def test_send_message_with_error(telegram_sender, message):
    # Arrange
    mock_bot = AsyncMock()
    mock_application = MagicMock()
    mock_application.bot = mock_bot
    
    # Configure the bot to raise an exception
    mock_bot.send_message.side_effect = Exception("Test error")
    
    with patch.object(telegram_sender, '_ensure_initialized', AsyncMock()) as mock_init:
        # Set the bot manually for the test
        telegram_sender._bot = mock_bot
        
        # Act & Assert
        with pytest.raises(Exception):
            await telegram_sender.send_message(message)
            
        mock_init.assert_called_once() 