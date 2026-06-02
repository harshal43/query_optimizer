import sqlparse
from typing import Dict, Any, List
from app.agents.base import BaseAgent, AgentState
from app.core.llm_router import llm_router
import logging

logger = logging.getLogger(__name__)

class QueryAnalyzer(BaseAgent):
    """Agent 1: Parses SQL and identifies anti-patterns using AST + LLM."""

    async def execute(self, state: AgentState) -> AgentState:
        step = self._get_step_number(state)

        # 1. Parse with sqlparse
        parsed = sqlparse.parse(state.original_query)
        tokens = []
        tables = []
        has_select_star = False
        has_where = False
        has_limit = False
        join_count = 0
        subquery_count = 0

        for stmt in parsed:
            for token in stmt.tokens:
                tokens.append(str(token))
                if token.ttype is None and hasattr(token, 'tokens'):
                    for sub in token.tokens:
                        if sub.ttype is None and hasattr(sub, 'tokens'):
                            # Check for tables
                            if 'FROM' in str(sub).upper() or 'JOIN' in str(sub).upper():
                                for t in sub.tokens:
                                    if t.ttype is None and not any(k in str(t).upper() for k in ['FROM', 'JOIN', 'ON', 'WHERE']):
                                        table_name = str(t).strip().strip('`"')
                                        if table_name and table_name not in tables:
                                            tables.append(table_name)

            query_upper = str(stmt).upper()
            if 'SELECT *' in query_upper or 'SELECT  *' in query_upper:
                has_select_star = True
            if 'WHERE' in query_upper:
                has_where = True
            if 'LIMIT' in query_upper:
                has_limit = True
            join_count += query_upper.count('JOIN')
            subquery_count += query_upper.count('SELECT')

        # 2. LLM semantic analysis
        system_prompt = """You are a Snowflake SQL expert. Analyze the given query and identify anti-patterns.
Respond ONLY with valid JSON in this exact format:
{
  "anti_patterns": [
    {
      "type": "name_of_pattern",
      "severity": "high|medium|low",
      "description": "brief explanation",
      "location": "which part of query"
    }
  ],
  "tables_accessed": ["table1", "table2"],
  "query_complexity": "simple|medium|complex",
  "estimated_rows_scanned": "small|medium|large|very_large"
}"""

        prompt = f"""Analyze this Snowflake SQL query for anti-patterns and optimization opportunities:

```sql
{state.original_query}
```

Basic AST analysis:
- Tables found: {tables}
- SELECT * detected: {has_select_star}
- WHERE clause present: {has_where}
- LIMIT present: {has_limit}
- JOIN count: {join_count}
- Subquery count: {subquery_count}

Provide your JSON analysis."""

        try:
            llm_result = await llm_router.generate_json(
                self.llm_provider, prompt, system_prompt, temperature=0.1
            )
            anti_patterns = llm_result.get("anti_patterns", [])
            tables = llm_result.get("tables_accessed", tables)
            complexity = llm_result.get("query_complexity", "medium")
            rows_scanned = llm_result.get("estimated_rows_scanned", "medium")
        except Exception as e:
            logger.error(f"LLM analysis failed: {e}")
            anti_patterns = []
            complexity = "medium"
            rows_scanned = "medium"

        # Add detected anti-patterns from AST if LLM missed them
        if has_select_star and not any("SELECT" in str(ap.get("type", "")).upper() for ap in anti_patterns):
            anti_patterns.insert(0, {
                "type": "select_star",
                "severity": "medium",
                "description": "Using SELECT * instead of specific columns increases data transfer and processing cost",
                "location": "SELECT clause"
            })

        if not has_where and not any("WHERE" in str(ap.get("type", "")).upper() for ap in anti_patterns):
            anti_patterns.append({
                "type": "missing_where",
                "severity": "high",
                "description": "No WHERE clause means full table scan",
                "location": "Main query"
            })

        if not has_limit and complexity == "simple":
            anti_patterns.append({
                "type": "missing_limit",
                "severity": "low",
                "description": "No LIMIT clause for exploration query",
                "location": "End of query"
            })

        state.parsed_ast = {
            "tokens": tokens[:50],  # Limit for storage
            "tables": tables,
            "has_select_star": has_select_star,
            "has_where": has_where,
            "has_limit": has_limit,
            "join_count": join_count,
            "subquery_count": subquery_count - 1 if subquery_count > 1 else 0,
            "complexity": complexity,
            "rows_scanned": rows_scanned
        }
        state.tables = tables
        state.anti_patterns = anti_patterns

        state.add_trace(
            self.agent_name, step,
            input_data=state.original_query,
            output_data=str(anti_patterns),
            reasoning=f"Detected {len(anti_patterns)} anti-patterns. Complexity: {complexity}."
        )

        return state
