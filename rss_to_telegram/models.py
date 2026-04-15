from dataclasses import dataclass


@dataclass
class Message:
    id: str
    link: str
    published: str
    title: str
    author: str
    content: str
    
    def to_telegram_message(self) -> str:
        """Format the message for Telegram."""
        message = f"**{self.title}**\n" if self.title else ""
        message += f"By: {self.author}\n" if self.author else ""
        message += f"Published: {self.published}\n" if self.published else ""
        message += f"\n{self.content}\n\n" if self.content else ""
        message += f"Link: {self.link}" if self.link else ""
        return message 