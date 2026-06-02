from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4

@dataclass
class AgentState:
    """Shared state object passed through all agents."""
    original_query: str
    optimization_id: UUID = field(default_factory=uuid4)
    session_id: Optional[UUID] = None
    llm_provider: str = "claude"

    # Parsed data
    parsed_ast: Optional[Dict[str, Any]] = None
    tables: list = field(default_factory=list)
    anti_patterns: list = field(default_factory=list)

    # Knowledge retrieval
    similar_patterns: list = field(default_factory=list)
    best_practices: list = field(default_factory=list)
    past_outcomes: list = field(default_factory=list)

    # Strategy & rewrite
    optimization_strategy: Optional[Dict[str, Any]] = None
    optimized_query: Optional[str] = None

    # Cost estimation
    original_credits: float = 0.0
    optimized_credits: float = 0.0
    savings_percent: float = 0.0
    warehouse_recommendation: Optional[str] = None

    # Validation
    is_valid: bool = False
    is_equivalent: bool = False
    validation_notes: str = ""

    # Explanation
    explanation: str = ""

    # A/B test
    variant_a: Optional[str] = None
    variant_b: Optional[str] = None
    variant_a_credits: float = 0.0
    variant_b_credits: float = 0.0
    ab_winner: Optional[str] = None

    # Trace
    agent_trace: list = field(default_factory=list)

    def add_trace(self, agent_name: str, step: int, input_data: str, output_data: str, reasoning: str = ""):
        self.agent_trace.append({
            "agent": agent_name,
            "step": step,
            "input": input_data,
            "output": output_data,
            "reasoning": reasoning,
            "timestamp": datetime.utcnow().isoformat()
        })

    def to_result(self) -> Dict[str, Any]:
        return {
            "optimization_id": str(self.optimization_id),
            "optimized_sql": self.optimized_query,
            "original_credits": self.original_credits,
            "optimized_credits": self.optimized_credits,
            "savings_percent": self.savings_percent,
            "explanation": self.explanation,
            "warehouse_recommendation": self.warehouse_recommendation,
            "is_valid": self.is_valid,
            "is_equivalent": self.is_equivalent,
            "validation_notes": self.validation_notes,
            "agent_trace": self.agent_trace,
            "variant_a": self.variant_a,
            "variant_b": self.variant_b,
            "variant_a_credits": self.variant_a_credits,
            "variant_b_credits": self.variant_b_credits,
            "ab_winner": self.ab_winner
        }


class BaseAgent(ABC):
    """Base class for all optimization agents."""

    def __init__(self, llm_provider: str = "claude"):
        self.llm_provider = llm_provider
        self.agent_name = self.__class__.__name__

    @abstractmethod
    async def execute(self, state: AgentState) -> AgentState:
        """Execute the agent's logic and return updated state."""
        pass

    def _get_step_number(self, state: AgentState) -> int:
        return len(state.agent_trace) + 1
