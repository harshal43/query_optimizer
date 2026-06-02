from typing import Dict, Any
from app.agents.base import BaseAgent, AgentState
from app.core.llm_router import llm_router
import logging

logger = logging.getLogger(__name__)

class ExplanationAgent(BaseAgent):
    """Agent 7: Generates human-readable explanation of optimizations."""

    async def execute(self, state: AgentState) -> AgentState:
        step = self._get_step_number(state)

        original = state.original_query
        optimized = state.optimized_query or original

        system_prompt = """You are a Snowflake SQL optimization expert explaining changes to healthcare data analysts.
Write a clear, concise explanation of what was changed and why.
Include:
- What anti-patterns were fixed
- Expected performance impact
- Credit savings estimate
- Any risks or caveats

Tone: Professional but accessible. Use bullet points."""

        prompt = f"""Explain the optimization changes for this healthcare query:

Original Query:
```sql
{original}
```

Optimized Query:
```sql
{optimized}
```

Anti-patterns detected: {[ap['type'] for ap in state.anti_patterns]}
Original credits: {state.original_credits}
Optimized credits: {state.optimized_credits}
Savings: {state.savings_percent:.1f}%
Warehouse recommendation: {state.warehouse_recommendation}
Validation: {'Passed' if state.is_valid and state.is_equivalent else 'Needs review'}

Write a concise explanation (3-5 bullet points) for a data analyst."""

        try:
            explanation = await llm_router.generate(
                self.llm_provider, prompt, system_prompt, temperature=0.3
            )
        except Exception as e:
            logger.error(f"Explanation generation failed: {e}")
            explanation = f"Optimization reduced estimated credits from {state.original_credits} to {state.optimized_credits} ({state.savings_percent:.1f}% savings)."

        state.explanation = explanation.strip()

        state.add_trace(
            self.agent_name, step,
            input_data="Optimization diff",
            output_data=explanation[:200],
            reasoning="Generated natural language summary"
        )

        return state
