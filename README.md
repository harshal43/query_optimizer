# Snowflake Query Optimizer - POC

An AI-powered, agentic Snowflake SQL query optimization system with adaptive learning, model-agnostic LLM support, and interactive visualization.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  FRONTEND (React + Redux + TypeScript + Tailwind)           │
│  ├── Query Editor with syntax highlighting                  │
│  ├── Side-by-Side SQL Comparator                            │
│  ├── Real-time Agent Workflow Visualizer (SSE)              │
│  ├── Cost Dashboard with Recharts                           │
│  ├── A/B Test Results Panel                                 │
│  └── Feedback Panel (Adaptive Learning)                     │
└─────────────────────────────────────────────────────────────┘
                              │ REST API + SSE
┌─────────────────────────────────────────────────────────────┐
│  BACKEND (FastAPI + Python)                                 │
│  ├── LLM Router (Claude / GPT / Gemini - Model Agnostic)    │
│  ├── Multi-Agent Orchestrator (7 Specialized Agents)        │
│  ├── FAISS Knowledge Manager (3 Indexes)                    │
│  ├── Heuristic Cost Estimator (Snowflake Credits)           │
│  └── Adaptive Learning Engine                               │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│  DATA LAYER                                                 │
│  ├── PostgreSQL (Sessions, Queries, Optimizations, Feedback)│
│  └── FAISS Vector DB (Patterns, Best Practices, Outcomes)   │
└─────────────────────────────────────────────────────────────┘
```

## Multi-Agent System

| # | Agent | Purpose |
|---|-------|---------|
| 1 | **Query Analyzer** | Parses SQL AST, identifies anti-patterns |
| 2 | **Knowledge Retrieval** | Searches FAISS for similar patterns & best practices |
| 3 | **Optimization Strategist** | Selects optimization rules based on success rates |
| 4 | **Query Rewriter** | Applies transformations to generate optimized SQL |
| 5 | **Cost Estimator** | Estimates Snowflake credits using heuristic model |
| 6 | **Validator** | Checks syntax validity and semantic equivalence |
| 7 | **Explanation Agent** | Generates human-readable summary of changes |

## Adaptive Learning (3 Loops)

1. **Historical Metrics**: Tracks pattern success rates and cumulative savings in PostgreSQL
2. **User Feedback**: Thumbs up/down updates FAISS outcome index and pattern scores
3. **A/B Testing**: 20% of queries get conservative vs aggressive variants, winner influences future strategy

## Model Agnostic LLM Support

Switch between providers via UI:
- **Claude Sonnet 4** (Anthropic)
- **GPT-4o** (OpenAI)
- **Gemini 2.5 Flash** (Google)

All use enterprise endpoints configured in `.env`.

## Healthcare Dummy Data

Pre-generated realistic healthcare queries with anti-patterns:
- `SELECT *` on patient tables (PHI compliance issue)
- Missing `WHERE` clauses on medical records
- Correlated subqueries for prescription counts
- Implicit cross joins between claims and patients
- String operations in `WHERE` clauses
- Missing `LIMIT` on exploration queries

## Quick Start (Manual Setup)

### Prerequisites
- Python 3.11+
- Node.js 20+
- PostgreSQL 15+ running on localhost:5432
- API keys for at least one LLM provider

### 1. Database Setup

```bash
# Create database
createdb snowflake_optimizer
# Or via psql: CREATE DATABASE snowflake_optimizer;
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Linux/Mac)
source venv/bin/activate
# Activate (Windows)
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Run the server
uvicorn app.main:app --reload --port 8000
```

The backend will:
- Auto-create all database tables on first run
- Auto-seed the FAISS knowledge base with healthcare best practices
- Start on http://localhost:8000
- Serve API docs at http://localhost:8000/docs

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

The frontend will:
- Start on http://localhost:3000
- Proxy API calls to http://localhost:8000
- Hot-reload on file changes

### 4. Access the Application

- **Frontend**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## Project Structure

```
snowflake_optimizer/
├── backend/
│   ├── app/
│   │   ├── agents/           # 7 optimization agents + orchestrator
│   │   ├── core/             # Config, DB, Models, LLM Router, Knowledge Manager
│   │   ├── routers/          # FastAPI endpoints (sessions, queries, snowflake, knowledge)
│   │   └── main.py           # App entry point
│   ├── requirements.txt
│   ├── .env                  # API keys (not committed)
│   └── .env.example          # Template for .env
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── store/            # Redux slices
│   │   ├── api/              # API client
│   │   ├── hooks/            # Custom hooks (useSSE)
│   │   └── types/            # TypeScript types
│   ├── package.json
│   ├── vite.config.ts
│   └── index.html
├── README.md
├── COMPONENTS.md             # Detailed component reference
└── .gitignore
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/sessions` | Create session |
| PUT | `/api/v1/sessions/{id}/llm` | Switch LLM provider |
| GET | `/api/v1/queries/optimize/stream` | **SSE** - Optimization stream |
| POST | `/api/v1/queries/optimizations/{id}/feedback` | Submit feedback |
| GET | `/api/v1/snowflake/history` | Dummy query history |
| POST | `/api/v1/knowledge/search` | Semantic search |
| POST | `/api/v1/knowledge/seed` | Seed initial healthcare knowledge |

## Environment Variables

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL connection string |
| `ANTHROPIC_API_KEY` | Claude API key |
| `ANTHROPIC_BASE_URL` | Enterprise Claude endpoint |
| `OPENAI_API_KEY` | OpenAI API key |
| `OPENAI_BASE_URL` | Enterprise OpenAI endpoint |
| `GOOGLE_API_KEY` | Google/Gemini API key |
| `GOOGLE_BASE_URL` | Enterprise Gemini endpoint |

## Tech Stack

**Frontend:** React 18, Redux Toolkit, TypeScript, Tailwind CSS, Recharts, Lucide Icons
**Backend:** FastAPI, SQLAlchemy (async), asyncpg, FAISS, sentence-transformers
**LLMs:** Claude Sonnet 4, GPT-4o, Gemini 2.5 Flash (model-agnostic via router)
**Database:** PostgreSQL 15
**Vector DB:** FAISS (local, CPU)

## License

MIT - POC for educational purposes.
