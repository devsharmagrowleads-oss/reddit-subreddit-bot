import asyncio
from datetime import datetime
from unittest import mock

import pytest
from fastapi import HTTPException

# Importing the app builds a database engine, which needs a live driver. These
# tests use a fake session, so skip engine creation.
with mock.patch("sqlalchemy.ext.asyncio.create_async_engine"):
    from app.api.endpoints.settings import update_setting
    from app.models.setting import Setting
    from app.schemas.setting import SettingUpdate


class FakeResult:
    def __init__(self, row):
        self.row = row

    def scalar_one_or_none(self):
        return self.row


class FakeSession:
    """In-memory stand-in for the AsyncSession calls update_setting makes."""

    def __init__(self, setting):
        self.setting = setting

    async def execute(self, query):
        return FakeResult(self.setting)

    async def flush(self):
        pass

    async def refresh(self, row):
        pass


def update(key, value):
    setting = Setting(id=1, key=key, value="old", updated_at=datetime(2000, 1, 1))
    db = FakeSession(setting)
    result = asyncio.run(update_setting(key=key, data=SettingUpdate(value=value), db=db))
    return result, setting


def test_numeric_setting_accepts_integer_value():
    result, setting = update("posts_per_day", "7")
    assert result.value == "7"
    assert setting.value == "7"


def test_numeric_setting_rejects_non_integer_value():
    with pytest.raises(HTTPException) as exc_info:
        update("posts_per_day", "not-a-number")
    assert exc_info.value.status_code == 400


def test_non_numeric_setting_accepts_any_value():
    result, setting = update("ai_tone", "blunt and direct")
    assert result.value == "blunt and direct"
