import asyncio
from typing import AsyncGenerator, Dict, Any, Optional
from uuid import UUID, uuid4
from datetime import datetime
from app.agents.base import AgentState
from app.agents.query_analyzer import QueryAnalyzer
from app.agents.knowledge_retrieval_agent import KnowledgeRetrievalAgent
from app.agents.optimization_strategist import OptimizationStrategist
from app.agents.query_rewriter import QueryRewriter
from app.agents.cost_estimator import CostEstimator
from app.agents.validator import Validator
from app.agents.explanation_agent import ExplanationAgent
from app.core.database import async_session
from app.core.models import Optimization, OptimizationStep, Query
from sqlalchemy import select
import logging

logger = logging.getLogger(__name__)

class AgentOrchestrator:
    """Orchestrates the multi-agent optimization workflow with SSE streaming."""

    def __init__(self, llm_provider: str = "claude"):
        self.llm_provider = llm_provider
        self.agents = [
            QueryAnalyzer(llm_provider),
            KnowledgeRetrievalAgent(llm_provider),
            OptimizationStrategist(llm_provider),
            QueryRewriter(llm_provider),
            CostEstimator(llm_provider),
            Validator(llm_provider),
            ExplanationAgent(llm_provider)
        ]

    async def run_optimization(
        self, 
        query: str, 
        session_id: UUID,
        warehouse: str = "SMALL",
        ab_test: bool = False
    ) -> AsyncGenerator[str, None]:
        """Run full optimization pipeline and yield SSE events."""

        state = AgentState(
            original_query=query,
            session_id=session_id,
            llm_provider=self.llm_provider
        )

        # Create optimization record in DB
        optimization_id = uuid4()
        state.optimization_id = optimization_id

        async with async_session() as db:
            # Get or create query record
            query_record = Query(
                id=uuid4(),
                session_id=session_id,
                original_sql=query,
                query_hash=""  # Could compute hash
            )
            db.add(query_record)
            await db.flush()

            opt_record = Optimization(
                id=optimization_id,
                query_id=query_record.id,
                status="running",
                est_credits_original=0.0,
                est_credits_optimized=0.0
            )
            db.add(opt_record)
            await db.commit()

        # Yield start event
        yield f"data: {self._sse_event('start', {'optimization_id': str(optimization_id), 'total_steps': len(self.agents)})}\n\n"

        try:
            # Run each agent sequentially
            for i, agent in enumerate(self.agents):
                agent_name = agent.agent_name

                # Yield running event
                yield f"data: {self._sse_event('step_running', {'step': i+1, 'agent': agent_name, 'total': len(self.agents)})}\n\n"

                # Execute agent
                state = await agent.execute(state)

                # Persist step to DB
                async with async_session() as db:
                    trace = state.agent_trace[-1] if state.agent_trace else {}
                    step_record = OptimizationStep(
                        id=uuid4(),
                        optimization_id=optimization_id,
                        agent_name=agent_name,
                        step_order=i+1,
                        input_data=trace.get("input", "")[:1000],
                        output_data=trace.get("output", "")[:1000],
                        reasoning=trace.get("reasoning", "")[:1000]
                    )
                    db.add(step_record)
                    await db.commit()

                # Yield completed event with output
                yield f"data: {self._sse_event('step_completed', {'step': i+1, 'agent': agent_name, 'output': trace.get('output', '')[:200]})}\n\n"

                # Small delay for UI animation
                await asyncio.sleep(0.3)

            # A/B test variant generation if requested
            if ab_test:
                state = await self._generate_ab_variants(state)
                yield f"data: {self._sse_event('ab_test', {'variant_a_credits': state.variant_a_credits, 'variant_b_credits': state.variant_b_credits, 'winner': state.ab_winner})}\n\n"

            # Final update to DB
            async with async_session() as db:
                result = await db.execute(select(Optimization).where(Optimization.id == optimization_id))
                opt = result.scalar_one()
                opt.status = "completed"
                opt.optimized_sql = state.optimized_query
                opt.est_credits_original = state.original_credits
                opt.est_credits_optimized = state.optimized_credits
                opt.savings_percent = state.savings_percent
                await db.commit()

            # Yield final result
            yield f"data: {self._sse_event('completed', state.to_result())}\n\n"

        except Exception as e:
            logger.error(f"Optimization failed: {e}", exc_info=True)
            async with async_session() as db:
                result = await db.execute(select(Optimization).where(Optimization.id == optimization_id))
                opt = result.scalar_one()
                opt.status = "failed"
                await db.commit()

            yield f"data: {self._sse_event('error', {'message': str(e)})}\n\n"

    async def _generate_ab_variants(self, state: AgentState) -> AgentState:
        """Generate conservative (A) and aggressive (B) variants for A/B testing."""
        # Variant A: Conservative (safe rewrites only)
        conservative_rules = [r for r in (state.optimization_strategy or {}).get("rules_to_apply", []) 
                             if r.get("risk_level") == "low"]

        # Variant B: Aggressive (all rules including high risk)
        aggressive_rules = (state.optimization_strategy or {}).get("rules_to_apply", [])

        # For POC, we'll use the same optimized query as A, and a more aggressive version as B
        # In a real implementation, you'd re-run the QueryRewriter with different strategies
        state.variant_a = state.optimized_query

        # B variant: add additional optimizations
        variant_b = state.optimized_query
        if "LIMIT" not in variant_b.upper():
            variant_b = variant_b.rstrip(";") + " LIMIT 500;"
        if "CLUSTER BY" not in variant_b.upper():
            # Add a comment suggesting clustering (can't actually add in SELECT)
            pass

        state.variant_b = variant_b

        # Estimate costs
        estimator = CostEstimator(self.llm_provider)
        state.variant_a_credits = estimator.estimate_credits(state.variant_a, state.warehouse_recommendation or "SMALL")
        state.variant_b_credits = estimator.estimate_credits(state.variant_b, state.warehouse_recommendation or "SMALL")

        if state.variant_b_credits < state.variant_a_credits:
            state.ab_winner = "B"
        else:
            state.ab_winner = "A"

        return state

    def _sse_event(self, event_type: str, data: Dict[str, Any]) -> str:
        """Format data as SSE JSON event."""
        import json
        return json.dumps({"type": event_type, "data": data, "timestamp": datetime.utcnow().isoformat()})


# Convenience function
async def run_optimization_stream(
    query: str,
    session_id: UUID,
    llm_provider: str = "claude",
    warehouse: str = "SMALL",
    ab_test: bool = False
) -> AsyncGenerator[str, None]:
    orchestrator = AgentOrchestrator(llm_provider)
    async for event in orchestrator.run_optimization(query, session_id, warehouse, ab_test):
        yield event
