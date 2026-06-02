# Snowflake Query Optimizer - Component Summary

## Backend Components (Python/FastAPI)

### Core Layer
| File | Purpose |
|------|---------|
| `app/core/config.py` | Pydantic settings with .env support for all LLM providers |
| `app/core/database.py` | Async SQLAlchemy engine + session factory |
| `app/core/models.py` | 8 PostgreSQL tables: users, sessions, queries, optimizations, steps, feedback, llm_configs, pattern_scores, knowledge_entries |
| `app/core/schemas.py` | Pydantic request/response models for all endpoints |
| `app/core/llm_router.py` | Unified LLM client for Claude, GPT, Gemini with fallback logic |
| `app/core/knowledge_manager.py` | FAISS index manager (3 indexes: patterns, best_practices, outcomes) with embedding via sentence-transformers |
| `app/core/healthcare_dummy_data.py` | 10 anti-pattern types, 12 healthcare tables, 50+ realistic queries, heuristic cost model |

### Agent Layer
| File | Agent | Purpose |
|------|-------|---------|
| `app/agents/base.py` | BaseAgent + AgentState | Shared state dataclass with trace logging |
| `app/agents/query_analyzer.py` | QueryAnalyzer | AST parsing (sqlparse) + LLM semantic analysis |
| `app/agents/knowledge_retrieval_agent.py` | KnowledgeRetrievalAgent | FAISS search across all 3 indexes with weighted scoring |
| `app/agents/optimization_strategist.py` | OptimizationStrategist | Rule selection based on pattern success rates + LLM reasoning |
| `app/agents/query_rewriter.py` | QueryRewriter | SQL transformation via LLM with code block extraction |
| `app/agents/cost_estimator.py` | CostEstimator | Heuristic credit estimation (warehouse size × anti-pattern penalties) |
| `app/agents/validator.py` | Validator | Syntax check (sqlparse) + semantic equivalence (LLM) |
| `app/agents/explanation_agent.py` | ExplanationAgent | Natural language summary of optimizations |
| `app/agents/orchestrator.py` | AgentOrchestrator | Sequential execution, SSE streaming, A/B variant generation, DB persistence |

### Router Layer
| File | Endpoints |
|------|-----------|
| `app/routers/sessions.py` | POST /sessions, GET /sessions/{id}, PUT /sessions/{id}/llm, POST /sessions/{id}/llm-config |
| `app/routers/queries.py` | POST /queries/optimize, GET /queries/optimize/stream (SSE), GET /optimizations/{id}, GET /optimizations/{id}/steps, POST /optimizations/{id}/feedback, POST /ab-test, GET /ab-test/{id}/results |
| `app/routers/snowflake.py` | GET /snowflake/status, POST /snowflake/connect, GET /snowflake/history, GET /snowflake/schemas, GET /snowflake/schemas/{table} |
| `app/routers/knowledge.py` | POST /knowledge/search, POST /knowledge/seed, GET /knowledge/stats |

## Frontend Components (React/Redux/TypeScript)

### Store (Redux Toolkit)
| File | State |
|------|-------|
| `store/index.ts` | Redux store configuration with 4 slices |
| `store/sessionSlice.ts` | Session, LLM config, Snowflake mock connection |
| `store/querySlice.ts` | Original SQL, optimization status, warehouse, A/B flag |
| `store/optimizationSlice.ts` | Result, agent steps, SSE event processing, feedback |
| `store/uiSlice.ts` | Active panel, theme, modals, sidebar |

### Components
| File | Purpose |
|------|---------|
| `components/Header.tsx` | Top bar with LLM selector + Snowflake connector |
| `components/Sidebar.tsx` | Navigation: Query, History, Knowledge, Settings |
| `components/LLMProviderSelector.tsx` | Toggle between Claude/GPT/Gemini |
| `components/SnowflakeConnector.tsx` | Mock connection UI with warehouse selector |
| `components/QueryEditor.tsx` | Textarea with sample query insertion + optimize button |
| `components/QueryPanel.tsx` | Tab container: Comparison / Agent Trace / Cost Analysis |
| `components/AgentWorkflowVisualizer.tsx` | Real-time 7-step timeline with progress bar |
| `components/SideBySideComparator.tsx` | Original vs Optimized SQL panels with validation badge |
| `components/CostDashboard.tsx` | Metric cards + Recharts bar chart + A/B results |
| `components/FeedbackPanel.tsx` | Thumbs up/down + comment with adaptive learning update |
| `components/HistoryPanel.tsx` | Table of 50 dummy healthcare queries |
| `components/KnowledgePanel.tsx` | Semantic search across FAISS knowledge base |
| `components/SettingsPanel.tsx` | LLM config display, session info, about |

### Hooks & API
| File | Purpose |
|------|---------|
| `hooks/useSSE.ts` | EventSource management with Redux dispatch |
| `api/index.ts` | Axios client + all API methods + SSE stream creator |
| `types/index.ts` | TypeScript interfaces for all data models |

## Infrastructure
| File | Purpose |
|------|---------|
| `docker-compose.yml` | Full stack: PostgreSQL + Backend + Frontend |
| `backend/Dockerfile` | Python 3.11 slim image |
| `frontend/Dockerfile` | Node 20 alpine image |
| `backend/.env` | API keys for all 3 LLM providers |
| `start.sh` | One-command startup script |
| `verify.py` | Project structure verification |

## Key Design Decisions

1. **SSE over WebSockets**: Server-to-client only, simpler than WebSockets
2. **FAISS over Pinecone**: Local, zero cost, no external dependency
3. **Heuristic cost model**: Fast, deterministic, avoids LLM hallucination on numbers
4. **Custom orchestrator**: Avoids LangGraph dependency for POC scope
5. **all-MiniLM-L6-v2**: 384 dim, fast, good enough for POC
6. **Healthcare domain**: Realistic PHI-aware scenarios for stakeholder demos
