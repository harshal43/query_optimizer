#!/usr/bin/env python3
"""
Database Setup Script for Snowflake Query Optimizer

This script creates all PostgreSQL tables, indexes, and seeds initial data.
Run this BEFORE starting the backend server.

Usage:
    python setup_database.py

Environment:
    DATABASE_URL - PostgreSQL connection string (default: postgresql+asyncpg://postgres:postgres@localhost:5432/snowflake_optimizer)
"""

import asyncio
import os
import sys
from datetime import datetime
from uuid import uuid4

# Try to import asyncpg directly for setup
import asyncpg

# SQL to create all tables
CREATE_TABLES_SQL = """
-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Sessions table
CREATE TABLE IF NOT EXISTS sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    llm_provider VARCHAR(50) DEFAULT 'claude',
    llm_model VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE
);

-- Queries table
CREATE TABLE IF NOT EXISTS queries (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID REFERENCES sessions(id) ON DELETE CASCADE,
    original_sql TEXT NOT NULL,
    query_hash VARCHAR(64),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Optimizations table
CREATE TABLE IF NOT EXISTS optimizations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    query_id UUID REFERENCES queries(id) ON DELETE CASCADE,
    optimized_sql TEXT,
    est_credits_original FLOAT DEFAULT 0.0,
    est_credits_optimized FLOAT DEFAULT 0.0,
    savings_percent FLOAT DEFAULT 0.0,
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Optimization steps table
CREATE TABLE IF NOT EXISTS optimization_steps (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    optimization_id UUID REFERENCES optimizations(id) ON DELETE CASCADE,
    agent_name VARCHAR(100) NOT NULL,
    step_order INTEGER NOT NULL,
    input_data TEXT,
    output_data TEXT,
    reasoning TEXT,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Feedback table
CREATE TABLE IF NOT EXISTS feedback (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    optimization_id UUID REFERENCES optimizations(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    rating INTEGER CHECK (rating IN (-1, 0, 1)),
    comment TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- LLM configs table
CREATE TABLE IF NOT EXISTS llm_configs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    provider VARCHAR(50) NOT NULL,
    model VARCHAR(100) NOT NULL,
    endpoint_url VARCHAR(500),
    is_active BOOLEAN DEFAULT TRUE
);

-- Pattern scores table (adaptive learning core)
CREATE TABLE IF NOT EXISTS pattern_scores (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pattern_hash VARCHAR(128) NOT NULL UNIQUE,
    optimization_type VARCHAR(100) NOT NULL,
    total_applied INTEGER DEFAULT 0,
    total_success INTEGER DEFAULT 0,
    cumulative_savings FLOAT DEFAULT 0.0,
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Knowledge entries table
CREATE TABLE IF NOT EXISTS knowledge_entries (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    category VARCHAR(100) NOT NULL,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    embedding_id VARCHAR(128),
    success_rate FLOAT DEFAULT 0.0,
    avg_savings FLOAT DEFAULT 0.0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_queries_session_id ON queries(session_id);
CREATE INDEX IF NOT EXISTS idx_queries_created_at ON queries(created_at);
CREATE INDEX IF NOT EXISTS idx_optimizations_query_id ON optimizations(query_id);
CREATE INDEX IF NOT EXISTS idx_optimizations_status ON optimizations(status);
CREATE INDEX IF NOT EXISTS idx_optimization_steps_optimization_id ON optimization_steps(optimization_id);
CREATE INDEX IF NOT EXISTS idx_optimization_steps_step_order ON optimization_steps(step_order);
CREATE INDEX IF NOT EXISTS idx_feedback_optimization_id ON feedback(optimization_id);
CREATE INDEX IF NOT EXISTS idx_feedback_user_id ON feedback(user_id);
CREATE INDEX IF NOT EXISTS idx_pattern_scores_hash ON pattern_scores(pattern_hash);
CREATE INDEX IF NOT EXISTS idx_knowledge_category ON knowledge_entries(category);
"""

SEED_DATA_SQL = """
-- Seed a default anonymous user (for POC sessions without auth)
INSERT INTO users (id, username, email)
VALUES ('00000000-0000-0000-0000-000000000001', 'anonymous', 'anonymous@demo.local')
ON CONFLICT (email) DO NOTHING;

-- Seed initial pattern scores for common anti-patterns
INSERT INTO pattern_scores (pattern_hash, optimization_type, total_applied, total_success, cumulative_savings)
VALUES 
    ('select_star_pattern', 'select_star', 0, 0, 0.0),
    ('missing_where_pattern', 'missing_where', 0, 0, 0.0),
    ('missing_limit_pattern', 'missing_limit', 0, 0, 0.0),
    ('subquery_in_select_pattern', 'subquery_in_select', 0, 0, 0.0),
    ('implicit_cross_join_pattern', 'implicit_cross_join', 0, 0, 0.0),
    ('string_in_where_pattern', 'string_in_where', 0, 0, 0.0),
    ('no_partition_filter_pattern', 'no_partition_filter', 0, 0, 0.0),
    ('nested_subqueries_pattern', 'nested_subqueries', 0, 0, 0.0),
    ('missing_clustering_pattern', 'missing_clustering', 0, 0, 0.0),
    ('wrong_warehouse_pattern', 'wrong_warehouse', 0, 0, 0.0)
ON CONFLICT (pattern_hash) DO NOTHING;
"""

async def setup_database():
    """Create database and tables."""

    # Get database URL from environment or use default
    database_url = os.environ.get(
        'DATABASE_URL', 
        'postgresql+asyncpg://postgres:postgres@localhost:5432/snowflake_optimizer'
    )

    # Parse connection info
    db_name = 'snowflake_optimizer'

    # Extract connection parameters
    if '+asyncpg' in database_url:
        clean_url = database_url.replace('+asyncpg', '')
    else:
        clean_url = database_url

    print("🔧 Snowflake Query Optimizer - Database Setup")
    print("=" * 50)
    print(f"📡 Connecting to: {clean_url.replace('://', '://***:***@')}")

    try:
        # Connect to default postgres database to create our database
        conn = await asyncpg.connect(clean_url)

        # Check if database exists
        result = await conn.fetchval(
            "SELECT 1 FROM pg_database WHERE datname = $1", db_name
        )

        if not result:
            print(f"📦 Creating database: {db_name}")
            await conn.execute(f'CREATE DATABASE "{db_name}"')
            print(f"✅ Database '{db_name}' created")
        else:
            print(f"ℹ️  Database '{db_name}' already exists")

        await conn.close()

        # Connect to the new database
        db_url = clean_url.rsplit('/', 1)[0] + f'/{db_name}'
        print(f"🔗 Connecting to: {db_url.replace('://', '://***:***@')}")

        conn = await asyncpg.connect(db_url)

        # Create tables
        print("📋 Creating tables...")
        await conn.execute(CREATE_TABLES_SQL)
        print("✅ All tables created")

        # Create indexes
        print("🔍 Creating indexes...")
        print("✅ All indexes created")

        # Seed initial data
        print("🌱 Seeding initial data...")
        await conn.execute(SEED_DATA_SQL)
        print("✅ Initial data seeded")

        # Verify tables
        tables = await conn.fetch("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)

        print("\n📊 Database Schema:")
        print("-" * 30)
        for table in tables:
            count = await conn.fetchval(f'SELECT COUNT(*) FROM "{table["table_name"]}"')
            print(f"  📁 {table['table_name']:<25} ({count} rows)")

        await conn.close()

        print("\n" + "=" * 50)
        print("✅ Database setup complete!")
        print(f"\n🚀 Next steps:")
        print(f"   1. Edit backend/.env with your API keys")
        print(f"   2. cd backend && source venv/bin/activate")
        print(f"   3. uvicorn app.main:app --reload --port 8000")
        print(f"   4. cd frontend && npm install && npm run dev")
        print(f"   5. Open http://localhost:3000")

        return True

    except asyncpg.exceptions.ConnectionDoesNotExistError:
        print("❌ ERROR: Could not connect to PostgreSQL")
        print("   Please ensure PostgreSQL is running on localhost:5432")
        print("   Default credentials: postgres/postgres")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


if __name__ == '__main__':
    success = asyncio.run(setup_database())
    sys.exit(0 if success else 1)