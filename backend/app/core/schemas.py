from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID

# --- LLM Config ---
class LLMConfigCreate(BaseModel):
    provider: str = Field(..., description="claude, gpt, or gemini")
    model: str
    endpoint_url: Optional[str] = None

class LLMConfigResponse(BaseModel):
    id: UUID
    provider: str
    model: str
    is_active: bool
    class Config:
        from_attributes = True

# --- Session ---
class SessionCreate(BaseModel):
    user_id: Optional[UUID] = None
    llm_provider: str = "claude"

class SessionResponse(BaseModel):
    id: UUID
    llm_provider: str
    llm_model: str
    created_at: datetime
    class Config:
        from_attributes = True

class SessionUpdate(BaseModel):
    llm_provider: Optional[str] = None
    llm_model: Optional[str] = None

# --- Query ---
class QuerySubmit(BaseModel):
    original_sql: str = Field(..., min_length=10)
    warehouse: str = "SMALL"
    ab_test: bool = False

class QueryResponse(BaseModel):
    id: UUID
    original_sql: str
    created_at: datetime
    class Config:
        from_attributes = True

# --- Optimization ---
class OptimizationResult(BaseModel):
    id: UUID
    optimized_sql: str
    original_credits: float
    optimized_credits: float
    savings_percent: float
    explanation: str
    warehouse_recommendation: Optional[str]
    status: str
    created_at: datetime
    class Config:
        from_attributes = True

class OptimizationStepOut(BaseModel):
    agent_name: str
    step_order: int
    input_data: Optional[str]
    output_data: Optional[str]
    reasoning: Optional[str]
    timestamp: datetime
    class Config:
        from_attributes = True

# --- Feedback ---
class FeedbackCreate(BaseModel):
    rating: int = Field(..., ge=-1, le=1)
    comment: Optional[str] = None

class FeedbackResponse(BaseModel):
    id: UUID
    rating: int
    comment: Optional[str]
    created_at: datetime
    class Config:
        from_attributes = True

# --- A/B Test ---
class ABTestResult(BaseModel):
    id: UUID
    original_credits: float
    variant_a_credits: float
    variant_b_credits: float
    winner: str
    savings_a: float
    savings_b: float
    class Config:
        from_attributes = True

# --- Snowflake Mock ---
class SnowflakeConnection(BaseModel):
    warehouse: str = "SMALL"
    database: str = "HEALTHCARE_DEMO"
    schema: str = "PUBLIC"

class SnowflakeStatus(BaseModel):
    connected: bool
    warehouse: str
    database: str
    schema: str
    mock_mode: bool = True

class QueryHistoryItem(BaseModel):
    id: str
    query_text: str
    warehouse: str
    credits_used: float
    duration_ms: int
    status: str
    executed_at: datetime

# --- Knowledge ---
class KnowledgeSearch(BaseModel):
    query: str
    top_k: int = 5

class KnowledgeEntryOut(BaseModel):
    title: str
    category: str
    content: str
    success_rate: float
    avg_savings: float
    class Config:
        from_attributes = True

# --- Agent Stream ---
class AgentStepStream(BaseModel):
    agent: str
    step: int
    status: str  # running, completed, error
    output: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
