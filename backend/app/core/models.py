from sqlalchemy import Column, String, DateTime, Float, Integer, Boolean, Text, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.core.database import Base
import uuid
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(100), nullable=False)
    email = Column(String(255), nullable=False, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    sessions = relationship("Session", back_populates="user")
    llm_configs = relationship("LLMConfig", back_populates="user")

class Session(Base):
    __tablename__ = "sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    llm_provider = Column(String(50), default="claude")
    llm_model = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)

    user = relationship("User", back_populates="sessions")
    queries = relationship("Query", back_populates="session")

class Query(Base):
    __tablename__ = "queries"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("sessions.id"))
    original_sql = Column(Text, nullable=False)
    query_hash = Column(String(64))
    metadata = Column(JSONB, default={})
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("Session", back_populates="queries")
    optimizations = relationship("Optimization", back_populates="query")

class Optimization(Base):
    __tablename__ = "optimizations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    query_id = Column(UUID(as_uuid=True), ForeignKey("queries.id"))
    optimized_sql = Column(Text)
    est_credits_original = Column(Float, default=0.0)
    est_credits_optimized = Column(Float, default=0.0)
    savings_percent = Column(Float, default=0.0)
    status = Column(String(50), default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)

    query = relationship("Query", back_populates="optimizations")
    steps = relationship("OptimizationStep", back_populates="optimization")
    feedback = relationship("Feedback", back_populates="optimization")

class OptimizationStep(Base):
    __tablename__ = "optimization_steps"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    optimization_id = Column(UUID(as_uuid=True), ForeignKey("optimizations.id"))
    agent_name = Column(String(100), nullable=False)
    step_order = Column(Integer, nullable=False)
    input_data = Column(Text)
    output_data = Column(Text)
    reasoning = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

    optimization = relationship("Optimization", back_populates="steps")

class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    optimization_id = Column(UUID(as_uuid=True), ForeignKey("optimizations.id"))
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    rating = Column(Integer)  # -1, 0, 1
    comment = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    optimization = relationship("Optimization", back_populates="feedback")

class LLMConfig(Base):
    __tablename__ = "llm_configs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    provider = Column(String(50), nullable=False)
    model = Column(String(100), nullable=False)
    endpoint_url = Column(String(500))
    is_active = Column(Boolean, default=True)

    user = relationship("User", back_populates="llm_configs")

class PatternScore(Base):
    __tablename__ = "pattern_scores"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pattern_hash = Column(String(128), nullable=False, unique=True)
    optimization_type = Column(String(100), nullable=False)
    total_applied = Column(Integer, default=0)
    total_success = Column(Integer, default=0)
    cumulative_savings = Column(Float, default=0.0)
    last_updated = Column(DateTime, default=datetime.utcnow)

class KnowledgeEntry(Base):
    __tablename__ = "knowledge_entries"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    category = Column(String(100), nullable=False)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    embedding_id = Column(String(128))
    success_rate = Column(Float, default=0.0)
    avg_savings = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
