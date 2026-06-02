import json
import re
from typing import Dict, Any
from app.agents.base import BaseAgent, AgentState
from app.core.llm_router import llm_router
import sqlparse
import logging

logger = logging.getLogger(__name__)

class Validator(BaseAgent):
    """Agent 6: Validates syntax and semantic equivalence."""

    async def execute(self, state: AgentState) -> AgentState:
        step = self._get_step_number(state)

        original = state.original_query
        optimized = state.optimized_query or original

        # 1. Syntax validation with sqlparse
        is_valid = True
        syntax_notes = []

        try:
            parsed_orig = sqlparse.parse(original)
            parsed_opt = sqlparse.parse(optimized)

            if not parsed_orig or not parsed_opt:
                is_valid = False
                syntax_notes.append("Failed to parse query")

            # Check for basic SQL structure
            for stmt in parsed_opt:
                stmt_str = str(stmt).upper().strip()
                if not any(stmt_str.startswith(kw) for kw in ['SELECT', 'WITH', 'INSERT', 'UPDATE', 'DELETE', 'CREATE', 'MERGE']):
                    is_valid = False
                    syntax_notes.append("Query does not start with valid SQL keyword")
        except Exception as e:
            is_valid = False
            syntax_notes.append(f"Parse error: {str(e)}")

        # 2. Semantic equivalence check with LLM
        system_prompt = """You are a SQL semantic equivalence validator. Determine if two queries produce the same result set.
Consider:
- Same columns (names can differ but data should match)
- Same row count
- Same filtering logic
- Same ordering (if ORDER BY present)
- Same aggregation levels

Respond ONLY with valid JSON:
{
  "is_equivalent": true|false,
  "confidence": 0.95,
  "differences": ["list of semantic differences"],
  "notes": "any additional notes"
}"""

        prompt = f"""Validate if these two Snowflake queries are semantically equivalent:

Original:
```sql
{original}
```

Optimized:
```sql
{optimized}
```

Tables involved: {state.tables}
Anti-patterns fixed: {[ap['type'] for ap in state.anti_patterns]}

Are they equivalent? Provide JSON response."""

        try:
            validation = await llm_router.generate_json(
                self.llm_provider, prompt, system_prompt, temperature=0.1
            )
            is_equivalent = validation.get("is_equivalent", False)
            confidence = validation.get("confidence", 0.5)
            notes = validation.get("notes", "")
            differences = validation.get("differences", [])
        except Exception as e:
            logger.error(f"LLM validation failed: {e}")
            is_equivalent = False
            confidence = 0.0
            notes = "Validation failed"
            differences = []

        state.is_valid = is_valid
        state.is_equivalent = is_equivalent
        state.validation_notes = "; ".join(syntax_notes + differences + [notes])

        state.add_trace(
            self.agent_name, step,
            input_data=f"Original vs Optimized",
            output_data=f"Valid: {is_valid}, Equivalent: {is_equivalent} (confidence: {confidence:.2f})",
            reasoning=f"Syntax: {'PASS' if is_valid else 'FAIL'}, Semantic: {'PASS' if is_equivalent else 'FAIL'}"
        )

        return state
