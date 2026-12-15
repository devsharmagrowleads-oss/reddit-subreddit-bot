import asyncio
from datetime import datetime
from unittest import mock

import pytest
from fastapi import HTTPException

# Importing the app builds a database engine, which needs a live driver. These
# tests use a fake session, so skip engine creation.
with mock.patch("sqlalchemy.ext.asyncio.create_async_engine"):
    from app.api.endpoints.sources import update_source
    from app.models.content_source import ContentSource, SourceType
    from app.schemas.content_source import SourceUpdate


class FakeResult:
    def __init__(self, row):
        self.row = row

    def scalar_one_or_none(self):
        return self.row


class FakeSession:
    """In-memory stand-in for the AsyncSession calls update_source makes."""

    def __init__(self, source):
        self.source = source

    async def execute(self, query):
        return FakeResult(self.source)

    async def flush(self):
        pass

    async def refresh(self, row):
        pass


def make_source(**fields):
    return ContentSource(id=1, is_active=True, created_at=datetime(2000, 1, 1), **fields)


def update(source, **fields):
    db = FakeSession(source)
    return asyncio.run(update_source(source_id=source.id, data=SourceUpdate(**fields), db=db))


def test_rejects_clearing_feed_url_on_rss_source():
    source = make_source(name="Blog", source_type=SourceType.RSS, feed_url="https://example.com/feed")
    with pytest.raises(HTTPException) as exc_info:
        update(source, feed_url=None)
    assert exc_info.value.status_code == 400


def test_rejects_blank_feed_url_on_rss_source():
    source = make_source(name="Blog", source_type=SourceType.RSS, feed_url="https://example.com/feed")
    with pytest.raises(HTTPException) as exc_info:
        update(source, feed_url="   ")
    assert exc_info.value.status_code == 400


def test_allows_replacing_feed_url_with_new_value():
    source = make_source(name="Blog", source_type=SourceType.RSS, feed_url="https://example.com/old")
    result = update(source, feed_url="https://example.com/new")
    assert result.feed_url == "https://example.com/new"


def test_allows_unrelated_field_update_on_rss_source():
    source = make_source(name="Blog", source_type=SourceType.RSS, feed_url="https://example.com/feed")
    result = update(source, is_active=False)
    assert result.is_active is False
    assert result.feed_url == "https://example.com/feed"


def test_manual_source_has_no_required_field():
    source = make_source(name="Manual", source_type=SourceType.MANUAL, feed_url=None)
    result = update(source, name="Renamed")
    assert result.name == "Renamed"
