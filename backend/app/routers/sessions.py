from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.models import Session, User, LLMConfig
from app.core.schemas import SessionCreate, SessionResponse, SessionUpdate, LLMConfigCreate, LLMConfigResponse
from uuid import UUID, uuid4
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/v1/sessions", tags=["sessions"])

@router.post("", response_model=SessionResponse)
async def create_session(session_data: SessionCreate, db: AsyncSession = Depends(get_db)):
    """Create a new optimization session."""
    # Create default user if not exists
    if session_data.user_id:
        user = await db.get(User, session_data.user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
    else:
        user = User(id=uuid4(), username="anonymous", email=f"anon_{uuid4().hex[:8]}@demo.com")
        db.add(user)
        await db.flush()
        session_data.user_id = user.id

    # Get LLM model for provider
    llm_model = "claude-sonnet-4"
    if session_data.llm_provider == "gpt":
        llm_model = "gpt-4o"
    elif session_data.llm_provider == "gemini":
        llm_model = "gemini-2.5-flash"

    session = Session(
        id=uuid4(),
        user_id=session_data.user_id,
        llm_provider=session_data.llm_provider,
        llm_model=llm_model,
        expires_at=datetime.utcnow() + timedelta(hours=24)
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session

@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(session_id: UUID, db: AsyncSession = Depends(get_db)):
    session = await db.get(Session, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session

@router.put("/{session_id}/llm", response_model=SessionResponse)
async def update_session_llm(session_id: UUID, update: SessionUpdate, db: AsyncSession = Depends(get_db)):
    session = await db.get(Session, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if update.llm_provider:
        session.llm_provider = update.llm_provider
        if update.llm_provider == "claude":
            session.llm_model = "claude-sonnet-4"
        elif update.llm_provider == "gpt":
            session.llm_model = "gpt-4o"
        elif update.llm_provider == "gemini":
            session.llm_model = "gemini-2.5-flash"

    if update.llm_model:
        session.llm_model = update.llm_model

    await db.commit()
    await db.refresh(session)
    return session

@router.post("/{session_id}/llm-config", response_model=LLMConfigResponse)
async def add_llm_config(session_id: UUID, config: LLMConfigCreate, db: AsyncSession = Depends(get_db)):
    session = await db.get(Session, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    llm_config = LLMConfig(
        id=uuid4(),
        user_id=session.user_id,
        provider=config.provider,
        model=config.model,
        endpoint_url=config.endpoint_url,
        is_active=True
    )
    db.add(llm_config)
    await db.commit()
    await db.refresh(llm_config)
    return llm_config
