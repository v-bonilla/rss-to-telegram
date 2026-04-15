import logging
from typing import Optional

from telegram import Bot
from telegram.ext import ApplicationBuilder

from rss_to_telegram.models import Message


class TelegramSender:
    """Sends messages to a Telegram chat."""
    
    def __init__(self, token: str, chat_id: int):
        """Initialize a Telegram sender.
        
        Args:
            token: Telegram bot token.
            chat_id: ID of the chat to send messages to.
        """
        self._logger = logging.getLogger(self.__class__.__name__)
        self._token = token
        self._chat_id = chat_id
        self._application = None
        self._bot: Optional[Bot] = None
    
    async def _ensure_initialized(self):
        """Ensure the Telegram bot is initialized."""
        if self._application is None:
            self._logger.debug("Initializing Telegram bot")
            self._application = ApplicationBuilder().token(self._token).build()
            self._bot = self._application.bot
    
    async def send_message(self, message: Message):
        """Send a message to the Telegram chat.
        
        Args:
            message: The message to send.
        
        Raises:
            Exception: If the message could not be sent.
        """
        await self._ensure_initialized()
        
        try:
            self._logger.debug(f"Sending message to Telegram: {message.id}")
            await self._bot.send_message(
                chat_id=self._chat_id,
                text=message.to_telegram_message(),
                parse_mode="Markdown"
            )
            self._logger.debug(f"Message sent: {message.id}")
        except Exception as e:
            self._logger.error(f"Error sending message to Telegram: {e}")
            raise 