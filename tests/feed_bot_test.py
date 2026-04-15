import asyncio
from unittest.mock import AsyncMock
import pytest
from rss_to_telegram.legacy import FeedBot, FeedEntry, FeedEntryStorage, FeedsScrapper


@pytest.fixture
def feed_urls():
    return [
        "https://example.com/feed1.rss",
        "https://example.com/feed2.rss",
        "https://example.com/feed3.rss",
        "https://example.com/feed4.rss",
    ]


@pytest.fixture
def feed_entries():
    entries = []
    for i in range(4):
        entries.append(
            FeedEntry(
                id=f"id_{i}",
                link=f"link_{i}",
                published=f"published_{i}",
                title=f"title_{i}",
                author=f"author_{i}",
                summary=f"summary_{i}"
            )
        )
    return entries


@pytest.fixture
def feed_entries_by_feed(feed_urls, feed_entries):
    return dict(zip(feed_urls, feed_entries))


@pytest.fixture
def feeds_scrapper(monkeypatch, feed_entries_by_feed):
    fs = FeedsScrapper([])
    monkeypatch.setattr(fs, "get_latest_entries", lambda: feed_entries_by_feed)
    return fs


@pytest.fixture
def empty_feed_entry_storage():
    return FeedEntryStorage()


@pytest.fixture
def full_feed_entry_storage(feed_entries_by_feed):
    fes = FeedEntryStorage()
    for feed_url, entry in feed_entries_by_feed.items():
        fes.update_last_entry(feed_url, entry)
    return fes


@pytest.mark.asyncio
async def test_pull_feeds_and_notify_with_empty_storage(
    monkeypatch, feeds_scrapper, empty_feed_entry_storage
):
    # Arrange
    bot = FeedBot(feeds_scrapper, empty_feed_entry_storage)

    mock_send_message = AsyncMock()
    monkeypatch.setattr(bot, "_send_message", mock_send_message)

    # Act
    await bot._pull_feeds_and_notify(None)

    # Assert
    assert mock_send_message.call_count == 4


@pytest.mark.asyncio
async def test_pull_feeds_and_notify_with_full_storage_no_new(
    monkeypatch, feeds_scrapper, full_feed_entry_storage
):
    # Arrange
    bot = FeedBot(feeds_scrapper, full_feed_entry_storage)

    mock_send_message = AsyncMock()
    monkeypatch.setattr(bot, "_send_message", mock_send_message)

    # Act
    await bot._pull_feeds_and_notify(None)

    # Assert
    mock_send_message.assert_not_called()


@pytest.fixture
def updated_entry():
    return FeedEntry(
        id="UPDATED",
        link="UPDATED",
        published="UPDATED",
        title="UPDATED",
        author="UPDATED",
        summary="UPDATED",
    )


@pytest.fixture
def feed_entries_by_feed_updated(feed_urls, feed_entries, updated_entry):
    feed_entries_updated = [updated_entry] + feed_entries[1:]
    return dict(zip(feed_urls, feed_entries_updated))


@pytest.fixture
def feeds_scrapper_updated(monkeypatch, feed_entries_by_feed_updated):
    fs = FeedsScrapper([])
    monkeypatch.setattr(fs, "get_latest_entries", lambda: feed_entries_by_feed_updated)
    return fs


@pytest.mark.asyncio
async def test_pull_feeds_and_notify_with_full_storage_one_new(
    monkeypatch, feeds_scrapper_updated, full_feed_entry_storage, updated_entry
):
    # Arrange
    bot = FeedBot(feeds_scrapper_updated, full_feed_entry_storage)

    mock_send_message = AsyncMock()
    monkeypatch.setattr(bot, "_send_message", mock_send_message)

    # Act
    await bot._pull_feeds_and_notify(None)

    # Assert
    mock_send_message.assert_called_once_with(None, updated_entry.to_string())
