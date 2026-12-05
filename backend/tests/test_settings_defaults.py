import asyncio
from datetime import datetime
from unittest import mock

# Importing the app builds a database engine, which needs a live driver. These
# tests use a fake session, so skip engine creation.
with mock.patch("sqlalchemy.ext.asyncio.create_async_engine"):
    from app.api.endpoints.settings import DEFAULT_SETTINGS, list_settings
    from app.models.setting import Setting


class FakeResult:
    def __init__(self, rows):
        self.rows = rows

    def scalars(self):
        return self

    def all(self):
        return self.rows


class FakeSession:
    """In-memory stand-in for the AsyncSession calls list_settings makes."""

    def __init__(self, rows=()):
        self.rows = []
        for row in rows:
            self.add(row)

    def add(self, row):
        row.id = len(self.rows) + 1
        row.updated_at = datetime(2000, 1, 1)
        self.rows.append(row)

    async def execute(self, query):
        return FakeResult(sorted(self.rows, key=lambda r: r.key))

    async def flush(self):
        pass


def list_values(db):
    return {s.key: s.value for s in asyncio.run(list_settings(db=db))}


def default_values():
    return {key: conf["value"] for key, conf in DEFAULT_SETTINGS.items()}


def test_empty_table_gets_all_defaults():
    assert list_values(FakeSession()) == default_values()


def test_partial_table_gets_missing_defaults_and_keeps_existing_values():
    db = FakeSession([Setting(key="bot_active", value="false")])

    assert list_values(db) == {**default_values(), "bot_active": "false"}
    assert len(db.rows) == len(DEFAULT_SETTINGS)


def test_listing_twice_does_not_duplicate_rows():
    db = FakeSession()
    list_values(db)
    list_values(db)

    assert len(db.rows) == len(DEFAULT_SETTINGS)
