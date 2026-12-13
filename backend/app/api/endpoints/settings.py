from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.setting import Setting
from app.schemas.setting import SettingUpdate, SettingResponse
from typing import List, Dict

router = APIRouter(prefix="/settings", tags=["settings"])

DEFAULT_SETTINGS = {
    "posts_per_day": {"value": "4", "description": "Number of posts to publish per day"},
    "comment_style": {"value": "mixed", "description": "Default comment style: expert, engagement, welcome, mixed"},
    "min_comment_delay_minutes": {"value": "5", "description": "Minimum delay before commenting on a new post"},
    "max_comment_delay_minutes": {"value": "30", "description": "Maximum delay before commenting on a new post"},
    "ai_tone": {"value": "helpful and conversational", "description": "Tone for AI-generated content"},
    "auto_approve_posts": {"value": "false", "description": "Automatically approve AI-generated posts"},
    "auto_approve_comments": {"value": "false", "description": "Automatically approve AI-generated comments"},
    "bot_active": {"value": "true", "description": "Master switch - enable/disable all automation"},
    "posting_hours_start": {"value": "8", "description": "Start hour for posting (24h format, UTC)"},
    "posting_hours_end": {"value": "22", "description": "End hour for posting (24h format, UTC)"},
}

# Settings whose value the worker tasks parse with int(). An unparsable value
# would raise uncaught inside a Celery task and silently stop that task from
# ever running again, so reject it here instead.
NUMERIC_SETTINGS = {
    "posts_per_day",
    "min_comment_delay_minutes",
    "max_comment_delay_minutes",
    "posting_hours_start",
    "posting_hours_end",
}

# The worker passes these two straight to random.randint(min, max), which
# raises ValueError if min > max, silently breaking comment generation for
# every post until someone notices the logs. Reject that combination here.
DELAY_SETTING_PAIR = {
    "min_comment_delay_minutes": "max_comment_delay_minutes",
    "max_comment_delay_minutes": "min_comment_delay_minutes",
}


@router.get("", response_model=List[SettingResponse])
async def list_settings(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Setting).order_by(Setting.key))
    settings = result.scalars().all()

    # Initialize any missing defaults. The table can be partly filled, e.g. when
    # the kill switch created "bot_active" before settings were first listed.
    existing_keys = {s.key for s in settings}
    missing_keys = [key for key in DEFAULT_SETTINGS if key not in existing_keys]
    if missing_keys:
        for key in missing_keys:
            conf = DEFAULT_SETTINGS[key]
            setting = Setting(key=key, value=conf["value"], description=conf["description"])
            db.add(setting)
        await db.flush()
        result = await db.execute(select(Setting).order_by(Setting.key))
        settings = result.scalars().all()

    return [SettingResponse.model_validate(s) for s in settings]


@router.get("/{key}", response_model=SettingResponse)
async def get_setting(key: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Setting).where(Setting.key == key))
    setting = result.scalar_one_or_none()
    if not setting:
        raise HTTPException(status_code=404, detail=f"Setting '{key}' not found")
    return SettingResponse.model_validate(setting)


@router.put("/{key}", response_model=SettingResponse)
async def update_setting(key: str, data: SettingUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Setting).where(Setting.key == key))
    setting = result.scalar_one_or_none()
    if not setting:
        raise HTTPException(status_code=404, detail=f"Setting '{key}' not found")

    if key in NUMERIC_SETTINGS:
        try:
            new_value = int(data.value)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Setting '{key}' must be an integer")

        if key in DELAY_SETTING_PAIR:
            other_key = DELAY_SETTING_PAIR[key]
            other_result = await db.execute(select(Setting).where(Setting.key == other_key))
            other_setting = other_result.scalar_one_or_none()
            other_default = DEFAULT_SETTINGS[other_key]["value"]
            try:
                other_value = int(other_setting.value if other_setting else other_default)
            except ValueError:
                other_value = int(other_default)

            min_value = new_value if key == "min_comment_delay_minutes" else other_value
            max_value = other_value if key == "min_comment_delay_minutes" else new_value
            if min_value > max_value:
                raise HTTPException(
                    status_code=400,
                    detail="min_comment_delay_minutes must not exceed max_comment_delay_minutes",
                )

    setting.value = data.value
    await db.flush()
    await db.refresh(setting)
    return SettingResponse.model_validate(setting)


@router.post("/kill-switch")
async def toggle_kill_switch(db: AsyncSession = Depends(get_db)):
    """Emergency stop - toggle all automation on/off."""
    result = await db.execute(select(Setting).where(Setting.key == "bot_active"))
    setting = result.scalar_one_or_none()
    if not setting:
        setting = Setting(key="bot_active", value="true", description="Master switch")
        db.add(setting)
        await db.flush()
        await db.refresh(setting)

    new_value = "false" if setting.value == "true" else "true"
    setting.value = new_value
    await db.flush()
    return {"bot_active": new_value, "message": f"Bot {'activated' if new_value == 'true' else 'deactivated'}"}
