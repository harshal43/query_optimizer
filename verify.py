#!/usr/bin/env python3
"""Verify the Snowflake Query Optimizer project structure and dependencies."""

import os
import sys

def check_file(path, required=True):
    exists = os.path.exists(path)
    status = "✅" if exists else ("❌" if required else "⚠️")
    req_text = "(required)" if required else "(optional)"
    print(f"  {status} {path} {req_text if not exists else ''}")
    return exists

print("🔍 Project Structure Verification")
print("=" * 50)

backend_files = [
    "backend/requirements.txt",
    "backend/.env",
    "backend/.env.example",
    "backend/app/main.py",
    "backend/app/core/config.py",
    "backend/app/core/database.py",
    "backend/app/core/models.py",
    "backend/app/core/schemas.py",
    "backend/app/core/llm_router.py",
    "backend/app/core/knowledge_manager.py",
    "backend/app/core/healthcare_dummy_data.py",
    "backend/app/agents/base.py",
    "backend/app/agents/query_analyzer.py",
    "backend/app/agents/knowledge_retrieval_agent.py",
    "backend/app/agents/optimization_strategist.py",
    "backend/app/agents/query_rewriter.py",
    "backend/app/agents/cost_estimator.py",
    "backend/app/agents/validator.py",
    "backend/app/agents/explanation_agent.py",
    "backend/app/agents/orchestrator.py",
    "backend/app/routers/sessions.py",
    "backend/app/routers/queries.py",
    "backend/app/routers/snowflake.py",
    "backend/app/routers/knowledge.py",
]

frontend_files = [
    "frontend/package.json",
    "frontend/vite.config.ts",
    "frontend/tsconfig.json",
    "frontend/tailwind.config.js",
    "frontend/postcss.config.js",
    "frontend/index.html",
    "frontend/src/main.tsx",
    "frontend/src/App.tsx",
    "frontend/src/index.css",
    "frontend/src/store/index.ts",
    "frontend/src/store/sessionSlice.ts",
    "frontend/src/store/querySlice.ts",
    "frontend/src/store/optimizationSlice.ts",
    "frontend/src/store/uiSlice.ts",
    "frontend/src/types/index.ts",
    "frontend/src/api/index.ts",
    "frontend/src/hooks/useSSE.ts",
    "frontend/src/components/Header.tsx",
    "frontend/src/components/Sidebar.tsx",
    "frontend/src/components/LLMProviderSelector.tsx",
    "frontend/src/components/SnowflakeConnector.tsx",
    "frontend/src/components/QueryEditor.tsx",
    "frontend/src/components/QueryPanel.tsx",
    "frontend/src/components/AgentWorkflowVisualizer.tsx",
    "frontend/src/components/SideBySideComparator.tsx",
    "frontend/src/components/CostDashboard.tsx",
    "frontend/src/components/FeedbackPanel.tsx",
    "frontend/src/components/HistoryPanel.tsx",
    "frontend/src/components/KnowledgePanel.tsx",
    "frontend/src/components/SettingsPanel.tsx",
]

root_files = [
    "README.md",
    ".gitignore",
    "COMPONENTS.md",
]

print("\n📁 Root Files:")
for f in root_files:
    check_file(f)

print("\n🐍 Backend Files:")
backend_ok = all(check_file(f) for f in backend_files)

print("\n⚛️ Frontend Files:")
frontend_ok = all(check_file(f) for f in frontend_files)

print("\n" + "=" * 50)
if backend_ok and frontend_ok:
    print("✅ All required files present!")
    print("\n🚀 Next steps:")
    print("   1. Ensure PostgreSQL is running on localhost:5432")
    print("   2. Edit backend/.env with your API keys")
    print("   3. cd backend && python -m venv venv && source venv/bin/activate")
    print("   4. pip install -r requirements.txt")
    print("   5. uvicorn app.main:app --reload --port 8000")
    print("   6. cd frontend && npm install && npm run dev")
    print("   7. Open http://localhost:3000")
    sys.exit(0)
else:
    print("❌ Some files are missing. Please check the structure.")
    sys.exit(1)
