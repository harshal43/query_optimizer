from fastapi import APIRouter, HTTPException
from app.core.schemas import KnowledgeSearch, KnowledgeEntryOut
from app.core.knowledge_manager import knowledge_manager

router = APIRouter(prefix="/api/v1/knowledge", tags=["knowledge"])

@router.post("/search")
async def search_knowledge(search: KnowledgeSearch):
    """Semantic search across knowledge base."""
    results = knowledge_manager.search_all(search.query, top_k=search.top_k)

    # Flatten and format
    all_entries = []
    for category, entries in results.items():
        for entry in entries:
            all_entries.append({
                "category": category,
                **entry
            })

    # Sort by similarity score
    all_entries.sort(key=lambda x: x.get("similarity_score", 0), reverse=True)

    return {
        "results": all_entries[:search.top_k],
        "total_found": len(all_entries)
    }

@router.post("/seed")
async def seed_knowledge():
    """Seed initial healthcare knowledge."""
    knowledge_manager.seed_healthcare_practices()
    knowledge_manager.seed_common_patterns()

    stats = knowledge_manager.get_stats()
    return {
        "status": "seeded",
        "stats": stats
    }

@router.get("/stats")
async def get_stats():
    """Get knowledge base statistics."""
    return knowledge_manager.get_stats()
