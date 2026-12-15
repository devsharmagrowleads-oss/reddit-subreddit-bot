from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.content_source import ContentSource
from app.schemas.content_source import SourceCreate, SourceUpdate, SourceResponse, REQUIRED_FIELD_BY_TYPE
from typing import List

router = APIRouter(prefix="/sources", tags=["content sources"])


@router.get("", response_model=List[SourceResponse])
async def list_sources(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ContentSource).order_by(ContentSource.created_at.desc()))
    sources = result.scalars().all()
    return [SourceResponse.model_validate(s) for s in sources]


@router.post("", response_model=SourceResponse)
async def create_source(data: SourceCreate, db: AsyncSession = Depends(get_db)):
    source = ContentSource(
        name=data.name,
        source_type=data.source_type,
        feed_url=data.feed_url,
        topic=data.topic,
        topic_keywords=data.topic_keywords,
        target_subreddit=data.target_subreddit,
        config=data.config,
    )
    db.add(source)
    await db.flush()
    await db.refresh(source)
    return SourceResponse.model_validate(source)


@router.patch("/{source_id}", response_model=SourceResponse)
async def update_source(source_id: int, data: SourceUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ContentSource).where(ContentSource.id == source_id))
    source = result.scalar_one_or_none()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(source, field, value)

    required_field = REQUIRED_FIELD_BY_TYPE.get(source.source_type)
    if required_field and not (getattr(source, required_field) or "").strip():
        raise HTTPException(
            status_code=400,
            detail=f"{required_field} is required for source_type '{source.source_type.value}'",
        )

    await db.flush()
    await db.refresh(source)
    return SourceResponse.model_validate(source)


@router.delete("/{source_id}")
async def delete_source(source_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ContentSource).where(ContentSource.id == source_id))
    source = result.scalar_one_or_none()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    await db.delete(source)
    return {"detail": "Source deleted"}
