import json
from typing import Dict, Any, List
from app.agents.base import BaseAgent, AgentState
from app.core.llm_router import llm_router
from app.core.knowledge_manager import knowledge_manager
import logging

logger = logging.getLogger(__name__)

class OptimizationStrategist(BaseAgent):
    """Agent 3: Selects optimization strategy based on analysis + knowledge."""

    async def execute(self, state: AgentState) -> AgentState:
        step = self._get_step_number(state)

        # Build strategy prompt
        patterns_info = "\n".join([
            f"- {p['optimization_type']}: success_rate={p.get('success_rate', 0):.2f}, avg_savings={p.get('avg_savings', 0):.1f}%, similarity={p.get('similarity_score', 0):.2f}"
            for p in state.similar_patterns[:5]
        ])

        practices_info = "\n".join([
            f"- {bp['title']} ({bp['category']}): {bp['content'][:100]}..."
            for bp in state.best_practices[:5]
        ])

        system_prompt = """You are a Snowflake query optimization strategist. Based on the query analysis and retrieved knowledge, create an ordered optimization strategy.
Respond ONLY with valid JSON:
{
  "rules_to_apply": [
    {
      "rule_id": "string",
      "rule_name": "string",
      "priority": 1,
      "description": "string",
      "expected_savings_percent": 15.0,
      "risk_level": "low|medium|high"
    }
  ],
  "strategy_reasoning": "string explaining why these rules were chosen",
  "warehouse_recommendation": "XSMALL|SMALL|MEDIUM|LARGE",
  "confidence_score": 0.85
}"""

        prompt = f"""Create an optimization strategy for this Snowflake query:

Original Query:
```sql
{state.original_query}
```

Anti-patterns detected:
{json.dumps(state.anti_patterns, indent=2)}

Similar patterns from knowledge base (with success rates):
{patterns_info}

Relevant best practices:
{practices_info}

Query complexity: {state.parsed_ast.get('complexity', 'medium') if state.parsed_ast else 'medium'}
Tables accessed: {state.tables}

Design the optimization strategy."""

        try:
            strategy = await llm_router.generate_json(
                self.llm_provider, prompt, system_prompt, temperature=0.2
            )
        except Exception as e:
            logger.error(f"Strategy generation failed: {e}")
            # Fallback strategy
            strategy = {
                "rules_to_apply": [
                    {
                        "rule_id": "select_star_fix",
                        "rule_name": "Replace SELECT * with specific columns",
                        "priority": 1,
                        "description": "Select only needed columns",
                        "expected_savings_percent": 20.0,
                        "risk_level": "low"
                    }
                ],
                "strategy_reasoning": "Fallback strategy due to LLM error",
                "warehouse_recommendation": "SMALL",
                "confidence_score": 0.5
            }

        state.optimization_strategy = strategy
        state.warehouse_recommendation = strategy.get("warehouse_recommendation", "SMALL")

        state.add_trace(
            self.agent_name, step,
            input_data=str(state.anti_patterns),
            output_data=str(strategy),
            reasoning=strategy.get("strategy_reasoning", "No reasoning provided")
        )

        return state
