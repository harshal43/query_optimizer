from typing import Dict, Any
from app.agents.base import BaseAgent, AgentState
from app.core.knowledge_manager import knowledge_manager
import logging

logger = logging.getLogger(__name__)

class KnowledgeRetrievalAgent(BaseAgent):
    """Agent 2: Retrieves relevant patterns and best practices from FAISS."""

    async def execute(self, state: AgentState) -> AgentState:
        step = self._get_step_number(state)

        # Build search query from parsed state
        search_query = f"""{state.original_query}
Anti-patterns: {[ap['type'] for ap in state.anti_patterns]}
Tables: {state.tables}
Complexity: {state.parsed_ast.get('complexity', 'medium') if state.parsed_ast else 'medium'}"""

        # Search all indexes
        results = knowledge_manager.search_all(search_query, top_k=5)

        state.similar_patterns = results.get("patterns", [])
        state.best_practices = results.get("best_practices", [])
        state.past_outcomes = results.get("outcomes", [])

        # Sort patterns by weighted score
        for pattern in state.similar_patterns:
            success_rate = pattern.get("success_rate", 0.5)
            avg_savings = pattern.get("avg_savings", 0)
            similarity = pattern.get("similarity_score", 0)
            pattern["weighted_score"] = (success_rate * 0.4) + (avg_savings / 100 * 0.3) + (similarity * 0.3)

        state.similar_patterns.sort(key=lambda x: x.get("weighted_score", 0), reverse=True)

        state.add_trace(
            self.agent_name, step,
            input_data=search_query,
            output_data=f"Retrieved {len(state.similar_patterns)} patterns, {len(state.best_practices)} practices, {len(state.past_outcomes)} outcomes",
            reasoning=f"Top pattern: {state.similar_patterns[0]['optimization_type'] if state.similar_patterns else 'none'} with score {state.similar_patterns[0]['weighted_score'] if state.similar_patterns else 0:.2f}"
        )

        return state
