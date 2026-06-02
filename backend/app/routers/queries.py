from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.models import Query, Optimization, Session
from app.core.schemas import QuerySubmit, QueryResponse, OptimizationResult, FeedbackCreate, FeedbackResponse, ABTestResult
from app.agents.orchestrator import run_optimization_stream
from app.core.knowledge_manager import knowledge_manager
from uuid import UUID, uuid4
from datetime import datetime
from fastapi.responses import StreamingResponse
import json
import asyncio

router = APIRouter(prefix="/api/v1/queries", tags=["queries"])

@router.post("/optimize")
async def submit_query(query_data: QuerySubmit, db: AsyncSession = Depends(get_db)):
    """Submit a query for optimization. Returns optimization_id immediately."""
    # Create query record
    query_id = uuid4()
    query_record = Query(
        id=query_id,
        original_sql=query_data.original_sql,
        query_hash="",
        metadata={"warehouse": query_data.warehouse, "ab_test": query_data.ab_test}
    )
    db.add(query_record)
    await db.commit()

    return {
        "query_id": str(query_id),
        "status": "submitted",
        "message": "Connect to SSE stream to receive optimization results"
    }

@router.get("/optimize/stream")
async def optimize_stream(
    query: str,
    session_id: UUID,
    warehouse: str = "SMALL",
    ab_test: bool = False,
    llm_provider: str = "claude",
    db: AsyncSession = Depends(get_db)
):
    """SSE stream for optimization progress."""
    # Verify session exists
    session = await db.get(Session, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    provider = llm_provider or session.llm_provider

    async def event_generator():
        async for event in run_optimization_stream(query, session_id, provider, warehouse, ab_test):
            yield event

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )

@router.get("/optimizations/{optimization_id}", response_model=OptimizationResult)
async def get_optimization(optimization_id: UUID, db: AsyncSession = Depends(get_db)):
    opt = await db.get(Optimization, optimization_id)
    if not opt:
        raise HTTPException(status_code=404, detail="Optimization not found")

    return {
        "id": opt.id,
        "optimized_sql": opt.optimized_sql or "",
        "original_credits": opt.est_credits_original,
        "optimized_credits": opt.est_credits_optimized,
        "savings_percent": opt.savings_percent,
        "explanation": "",  # Could join with explanation from trace
        "warehouse_recommendation": "",
        "status": opt.status,
        "created_at": opt.created_at
    }

@router.get("/optimizations/{optimization_id}/steps")
async def get_optimization_steps(optimization_id: UUID, db: AsyncSession = Depends(get_db)):
    from app.core.models import OptimizationStep
    result = await db.execute(
        select(OptimizationStep).where(OptimizationStep.optimization_id == optimization_id).order_by(OptimizationStep.step_order)
    )
    steps = result.scalars().all()
    return [
        {
            "agent_name": step.agent_name,
            "step_order": step.step_order,
            "input_data": step.input_data,
            "output_data": step.output_data,
            "reasoning": step.reasoning,
            "timestamp": step.timestamp
        }
        for step in steps
    ]

@router.post("/optimizations/{optimization_id}/feedback", response_model=FeedbackResponse)
async def submit_feedback(optimization_id: UUID, feedback: FeedbackCreate, db: AsyncSession = Depends(get_db)):
    from app.core.models import Feedback

    opt = await db.get(Optimization, optimization_id)
    if not opt:
        raise HTTPException(status_code=404, detail="Optimization not found")

    feedback_record = Feedback(
        id=uuid4(),
        optimization_id=optimization_id,
        user_id=opt.query.session_id,  # Simplified
        rating=feedback.rating,
        comment=feedback.comment
    )
    db.add(feedback_record)
    await db.commit()
    await db.refresh(feedback_record)

    # Update knowledge base if positive feedback
    if feedback.rating == 1:
        # Add to FAISS outcomes index
        knowledge_manager.add_outcome(
            query_text=opt.query.original_sql,
            optimization_description=opt.optimized_sql or "",
            credits_saved=opt.est_credits_original - opt.est_credits_optimized,
            user_rating=feedback.rating,
            optimization_id=str(optimization_id)
        )

    return feedback_record

@router.post("/ab-test")
async def create_ab_test(query_data: QuerySubmit, db: AsyncSession = Depends(get_db)):
    """Create A/B test for a query."""
    # Similar to optimize but with ab_test=True
    query_id = uuid4()
    query_record = Query(
        id=query_id,
        original_sql=query_data.original_sql,
        metadata={"warehouse": query_data.warehouse, "ab_test": True}
    )
    db.add(query_record)
    await db.commit()

    return {
        "query_id": str(query_id),
        "status": "ab_test_submitted",
        "message": "Connect to SSE stream for A/B test results"
    }

@router.get("/ab-test/{test_id}/results", response_model=ABTestResult)
async def get_ab_results(test_id: UUID, db: AsyncSession = Depends(get_db)):
    # Simplified - in real implementation, would store A/B results separately
    return {
        "id": test_id,
        "original_credits": 10.0,
        "variant_a_credits": 7.5,
        "variant_b_credits": 6.2,
        "winner": "B",
        "savings_a": 25.0,
        "savings_b": 38.0
    }
