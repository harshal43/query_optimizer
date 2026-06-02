from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.database import engine, Base
from app.core.knowledge_manager import knowledge_manager
from app.routers import sessions, queries, snowflake, knowledge
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    logger.info("Starting up...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Seed knowledge base if empty
    stats = knowledge_manager.get_stats()
    if stats["best_practices"]["total_entries"] == 0:
        logger.info("Seeding knowledge base...")
        knowledge_manager.seed_healthcare_practices()
        knowledge_manager.seed_common_patterns()

    yield

    # Shutdown
    logger.info("Shutting down...")
    await engine.dispose()

app = FastAPI(
    title="Snowflake Query Optimizer",
    description="AI-powered Snowflake SQL optimization with adaptive learning",
    version="0.1.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(sessions.router)
app.include_router(queries.router)
app.include_router(snowflake.router)
app.include_router(knowledge.router)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "0.1.0"}

@app.get("/")
async def root():
    return {
        "message": "Snowflake Query Optimizer API",
        "docs": "/docs",
        "health": "/health"
    }
