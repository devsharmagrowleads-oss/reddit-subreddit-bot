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
    """In-memory stand-in for the AsyncSession calls update_setting makes.

    Holds the setting being updated plus any other settings (e.g. the
    paired min/max delay setting) that update_setting looks up by key.
    """

    def __init__(self, setting, other_settings=()):
        self.setting = setting
        self.by_key = {s.key: s for s in other_settings}
        self.by_key[setting.key] = setting

    async def execute(self, query):
        key = query.whereclause.right.value
        return FakeResult(self.by_key.get(key))

    async def flush(self):
        pass

    async def refresh(self, row):
        pass


def update(key, value, other_settings=()):
    setting = Setting(id=1, key=key, value="old", updated_at=datetime(2000, 1, 1))
    db = FakeSession(setting, other_settings)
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


def test_rejects_min_comment_delay_above_existing_max():
    with pytest.raises(HTTPException) as exc_info:
        update(
            "min_comment_delay_minutes",
            "60",
            other_settings=[Setting(id=2, key="max_comment_delay_minutes", value="30")],
        )
    assert exc_info.value.status_code == 400


def test_rejects_max_comment_delay_below_existing_min():
    with pytest.raises(HTTPException) as exc_info:
        update(
            "max_comment_delay_minutes",
            "2",
            other_settings=[Setting(id=2, key="min_comment_delay_minutes", value="5")],
        )
    assert exc_info.value.status_code == 400


def test_accepts_min_comment_delay_equal_to_existing_max():
    result, setting = update(
        "min_comment_delay_minutes",
        "30",
        other_settings=[Setting(id=2, key="max_comment_delay_minutes", value="30")],
    )
    assert result.value == "30"


def test_accepts_min_comment_delay_when_max_not_yet_set():
    result, setting = update("min_comment_delay_minutes", "10")
    assert result.value == "10"
