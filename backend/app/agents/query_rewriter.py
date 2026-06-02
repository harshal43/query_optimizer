import json
import re
from typing import Dict, Any
from app.agents.base import BaseAgent, AgentState
from app.core.llm_router import llm_router
import logging

logger = logging.getLogger(__name__)

class QueryRewriter(BaseAgent):
    """Agent 4: Rewrites SQL based on optimization strategy."""

    # Basic rule-based rewrites for common patterns
    RULES = {
        "select_star_fix": {
            "pattern": r"SELECT\s+\*",
            "description": "Replace SELECT * with specific columns"
        },
        "add_limit": {
            "pattern": r"(SELECT\s+.*?)(?!.*LIMIT)(?!.*OFFSET)$",
            "description": "Add LIMIT 100 for exploration queries"
        },
        "explicit_join": {
            "pattern": r"FROM\s+(\w+)\s+(\w+),\s*(\w+)\s+(\w+)\s+WHERE",
            "description": "Convert implicit cross join to explicit INNER JOIN"
        }
    }

    async def execute(self, state: AgentState) -> AgentState:
        step = self._get_step_number(state)

        strategy = state.optimization_strategy or {}
        rules = strategy.get("rules_to_apply", [])

        # Build rewrite prompt
        rules_desc = "\n".join([
            f"{i+1}. {r['rule_name']} (priority: {r['priority']}, risk: {r['risk_level']})"
            for i, r in enumerate(rules)
        ])

        system_prompt = """You are a Snowflake SQL query rewriter. Apply the given optimization rules to rewrite the query.
Rules:
- Preserve query semantics exactly (same result set)
- Use Snowflake-specific syntax
- Add comments explaining each change
- Respond ONLY with the rewritten SQL inside a code block
- Do NOT change table names or column names unless explicitly required by the rule

Output format:
```sql
-- Rewritten query with comments
<rewritten SQL>
```"""

        prompt = f"""Rewrite this Snowflake query according to the optimization strategy:

Original Query:
```sql
{state.original_query}
```

Optimization rules to apply:
{rules_desc}

Tables: {state.tables}
Anti-patterns to fix: {[ap['type'] for ap in state.anti_patterns]}

Provide the rewritten SQL only."""

        try:
            rewritten = await llm_router.generate(self.llm_provider, prompt, system_prompt, temperature=0.1)
            # Extract SQL from code block
            sql_match = re.search(r'```sql\s*(.*?)```', rewritten, re.DOTALL)
            if sql_match:
                optimized_sql = sql_match.group(1).strip()
            else:
                optimized_sql = rewritten.strip()
        except Exception as e:
            logger.error(f"Query rewrite failed: {e}")
            optimized_sql = state.original_query  # Fallback

        state.optimized_query = optimized_sql

        # Generate variant B if A/B test requested (simplified: more aggressive version)
        if state.variant_a is None:  # This will be set by orchestrator if AB test
            pass

        state.add_trace(
            self.agent_name, step,
            input_data=str(rules),
            output_data=optimized_sql[:500],
            reasoning=f"Applied {len(rules)} optimization rules"
        )

        return state
