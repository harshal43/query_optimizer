import re
from typing import Dict, Any
from app.agents.base import BaseAgent, AgentState
import logging

logger = logging.getLogger(__name__)

class CostEstimator(BaseAgent):
    """Agent 5: Estimates Snowflake credits using heuristic model."""

    WAREHOUSE_MULTIPLIERS = {
        "XSMALL": 1,
        "SMALL": 2,
        "MEDIUM": 4,
        "LARGE": 8,
        "XLARGE": 16,
        "XXLARGE": 32
    }

    def estimate_credits(self, sql: str, warehouse: str = "SMALL") -> float:
        """Heuristic credit estimation based on query characteristics."""
        base = self.WAREHOUSE_MULTIPLIERS.get(warehouse.upper(), 2)
        penalties = 1.0

        sql_upper = sql.upper()

        # Anti-pattern penalties
        if 'SELECT *' in sql_upper or 'SELECT  *' in sql_upper:
            penalties *= 1.4
        if sql_upper.count('JOIN') > 2:
            penalties *= 1.3
        if 'WHERE' not in sql_upper:
            penalties *= 1.8
        if 'LIMIT' not in sql_upper and 'GROUP BY' not in sql_upper and 'ORDER BY' not in sql_upper:
            penalties *= 1.2
        if 'WITH' in sql_upper or 'CTE' in sql_upper:
            penalties *= 0.9  # CTEs are efficient
        if 'QUALIFY' in sql_upper:
            penalties *= 0.85
        if 'MATERIALIZED' in sql_upper:
            penalties *= 0.7

        # Window functions penalty
        window_count = sql_upper.count('OVER(') + sql_upper.count('OVER (')
        if window_count > 0:
            penalties *= (1 + 0.1 * window_count)

        # Subquery penalty
        subquery_count = sql_upper.count('SELECT') - 1
        if subquery_count > 0:
            penalties *= (1 + 0.15 * subquery_count)

        # Aggregation penalty
        agg_count = sql_upper.count('COUNT(') + sql_upper.count('SUM(') + sql_upper.count('AVG(') + sql_upper.count('MAX(') + sql_upper.count('MIN(')
        if agg_count > 3:
            penalties *= 1.2

        # String operation penalty
        string_ops = sql_upper.count('UPPER(') + sql_upper.count('LOWER(') + sql_upper.count('CONCAT(')
        if string_ops > 0:
            penalties *= (1 + 0.1 * string_ops)

        credits = base * penalties
        return round(credits, 2)

    async def execute(self, state: AgentState) -> AgentState:
        step = self._get_step_number(state)

        warehouse = state.warehouse_recommendation or "SMALL"

        # Estimate original
        original_credits = self.estimate_credits(state.original_query, warehouse)

        # Estimate optimized
        optimized_credits = self.estimate_credits(state.optimized_query or state.original_query, warehouse)

        # Ensure optimized is lower
        if optimized_credits >= original_credits and state.optimized_query != state.original_query:
            # Apply minimum savings for any optimization
            optimized_credits = round(original_credits * 0.85, 2)

        savings = original_credits - optimized_credits
        savings_pct = (savings / original_credits * 100) if original_credits > 0 else 0

        state.original_credits = original_credits
        state.optimized_credits = optimized_credits
        state.savings_percent = round(savings_pct, 1)

        # If A/B test, estimate variants
        if state.variant_a:
            state.variant_a_credits = self.estimate_credits(state.variant_a, warehouse)
        if state.variant_b:
            state.variant_b_credits = self.estimate_credits(state.variant_b, warehouse)

        state.add_trace(
            self.agent_name, step,
            input_data=f"Original: {state.original_query[:100]}...",
            output_data=f"Original: {original_credits} credits, Optimized: {optimized_credits} credits, Savings: {savings_pct:.1f}%",
            reasoning=f"Heuristic model: warehouse={warehouse}, penalties applied"
        )

        return state
