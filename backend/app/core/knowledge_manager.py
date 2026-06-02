import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any, Optional, Tuple
import os
import pickle
import json
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class KnowledgeManager:
    """Manages 3 FAISS indexes for query optimization knowledge."""

    INDEX_NAMES = ["patterns", "best_practices", "outcomes"]
    DIMENSION = 384  # all-MiniLM-L6-v2

    def __init__(self, data_dir: str = "./faiss_data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)

        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.indexes: Dict[str, faiss.IndexFlatIP] = {}
        self.metadata: Dict[str, List[Dict]] = {}

        self._load_or_create_indexes()

    def _load_or_create_indexes(self):
        for name in self.INDEX_NAMES:
            index_path = os.path.join(self.data_dir, f"{name}.index")
            meta_path = os.path.join(self.data_dir, f"{name}_meta.pkl")

            if os.path.exists(index_path) and os.path.exists(meta_path):
                self.indexes[name] = faiss.read_index(index_path)
                with open(meta_path, 'rb') as f:
                    self.metadata[name] = pickle.load(f)
                logger.info(f"Loaded {name} index with {len(self.metadata[name])} entries")
            else:
                self.indexes[name] = faiss.IndexFlatIP(self.DIMENSION)
                self.metadata[name] = []
                logger.info(f"Created new {name} index")

    def _save_index(self, name: str):
        index_path = os.path.join(self.data_dir, f"{name}.index")
        meta_path = os.path.join(self.data_dir, f"{name}_meta.pkl")
        faiss.write_index(self.indexes[name], index_path)
        with open(meta_path, 'wb') as f:
            pickle.dump(self.metadata[name], f)

    def embed(self, text: str) -> np.ndarray:
        """Create embedding for a text."""
        embedding = self.model.encode(text, convert_to_numpy=True)
        faiss.normalize_L2(embedding.reshape(1, -1))
        return embedding

    def add_pattern(self, pattern_text: str, pattern_id: str, optimization_type: str, 
                    success_rate: float = 0.0, avg_savings: float = 0.0):
        """Add a query pattern to the patterns index."""
        embedding = self.embed(pattern_text)
        self.indexes["patterns"].add(embedding.reshape(1, -1))
        self.metadata["patterns"].append({
            "pattern_id": pattern_id,
            "optimization_type": optimization_type,
            "success_rate": success_rate,
            "avg_savings": avg_savings,
            "pattern_text": pattern_text,
            "added_at": datetime.utcnow().isoformat()
        })
        self._save_index("patterns")

    def add_best_practice(self, content: str, title: str, category: str, 
                          priority: int = 1, source: str = "system"):
        """Add a best practice to the best_practices index."""
        embedding = self.embed(content)
        self.indexes["best_practices"].add(embedding.reshape(1, -1))
        self.metadata["best_practices"].append({
            "title": title,
            "category": category,
            "content": content,
            "priority": priority,
            "source": source,
            "added_at": datetime.utcnow().isoformat()
        })
        self._save_index("best_practices")

    def add_outcome(self, query_text: str, optimization_description: str, 
                    credits_saved: float, user_rating: int, optimization_id: str):
        """Add an optimization outcome to the outcomes index."""
        combined_text = f"Query: {query_text}\nOptimization: {optimization_description}"
        embedding = self.embed(combined_text)
        self.indexes["outcomes"].add(embedding.reshape(1, -1))
        self.metadata["outcomes"].append({
            "optimization_id": optimization_id,
            "credits_saved": credits_saved,
            "user_rating": user_rating,
            "combined_text": combined_text,
            "added_at": datetime.utcnow().isoformat()
        })
        self._save_index("outcomes")

    def search(self, index_name: str, query_text: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Search a specific index."""
        if index_name not in self.indexes:
            raise ValueError(f"Unknown index: {index_name}")

        embedding = self.embed(query_text)
        scores, indices = self.indexes[index_name].search(embedding.reshape(1, -1), top_k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self.metadata[index_name]):
                continue
            meta = self.metadata[index_name][idx].copy()
            meta["similarity_score"] = float(score)
            results.append(meta)

        return results

    def search_all(self, query_text: str, top_k: int = 5) -> Dict[str, List[Dict[str, Any]]]:
        """Search all indexes and return combined results."""
        return {
            "patterns": self.search("patterns", query_text, top_k),
            "best_practices": self.search("best_practices", query_text, top_k),
            "outcomes": self.search("outcomes", query_text, top_k)
        }

    def get_stats(self) -> Dict[str, Any]:
        """Return statistics about all indexes."""
        return {
            name: {
                "total_entries": len(self.metadata[name]),
                "index_size_mb": os.path.getsize(os.path.join(self.data_dir, f"{name}.index")) / (1024 * 1024)
                if os.path.exists(os.path.join(self.data_dir, f"{name}.index")) else 0
            }
            for name in self.INDEX_NAMES
        }

    def seed_healthcare_practices(self):
        """Seed initial healthcare best practices."""
        practices = [
            {
                "title": "Avoid SELECT * on Patient Tables",
                "content": "Patient tables contain PHI columns (SSN, address, phone). Always select specific columns needed for analysis. Reduces scan by 15-30% and improves HIPAA compliance.",
                "category": "column_selection",
                "priority": 1
            },
            {
                "title": "Filter by Visit Date on Medical Records",
                "content": "Medical records tables are typically partitioned by visit_date. Always include a date range filter to enable partition pruning. Missing date filters cause full table scans.",
                "category": "partition_pruning",
                "priority": 1
            },
            {
                "title": "Use CTEs for Complex Patient Analytics",
                "content": "Replace nested subqueries with Common Table Expressions (CTEs) for patient cohort analysis. CTEs improve readability and allow Snowflake to optimize execution plans.",
                "category": "query_structure",
                "priority": 2
            },
            {
                "title": "Materialize Insurance Claims Aggregations",
                "content": "For repeated insurance claims analysis (monthly reports, payer dashboards), create materialized views or temporary tables for aggregated metrics.",
                "category": "materialization",
                "priority": 2
            },
            {
                "title": "Right-Size Warehouse for Lab Result Queries",
                "content": "Lab result queries are typically I/O bound, not compute bound. Use XSMALL or SMALL warehouses. Large warehouses waste credits for simple filtering.",
                "category": "warehouse_sizing",
                "priority": 3
            },
            {
                "title": "Cluster Billing Table by Service Date",
                "content": "The billing table should have clustering keys on service_date and payment_status. This dramatically improves query performance for revenue cycle reports.",
                "category": "clustering",
                "priority": 2
            },
            {
                "title": "Use JOIN Instead of Correlated Subqueries",
                "content": "Correlated subqueries in SELECT (e.g., counting prescriptions per patient) are N+1 queries. Convert to JOINs with GROUP BY for 10x performance improvement.",
                "category": "join_optimization",
                "priority": 1
            },
            {
                "title": "Add LIMIT to Ad-Hoc Exploration Queries",
                "content": "Healthcare analysts often explore large datasets. Always add LIMIT 100 or 1000 to ad-hoc queries to prevent accidental full table scans and credit waste.",
                "category": "exploration",
                "priority": 1
            },
            {
                "title": "Cache Vital Signs Aggregations",
                "content": "Vital signs are recorded frequently but aggregated infrequently. Use RESULT_CACHE or materialized views for common aggregations (avg BP by patient, max heart rate).",
                "category": "caching",
                "priority": 3
            },
            {
                "title": "Use QUALIFY for Window Function Filtering",
                "content": "When filtering on window functions (e.g., latest diagnosis per patient), use QUALIFY instead of wrapping in a subquery. More efficient and readable.",
                "category": "window_functions",
                "priority": 2
            },
            {
                "title": "Avoid String Functions in WHERE Clauses",
                "content": "Functions like UPPER(), LOWER(), CONCAT() in WHERE clauses prevent predicate pushdown. Pre-process data or use case-insensitive collation instead.",
                "category": "predicate_pushdown",
                "priority": 2
            },
            {
                "title": "Use Appropriate Data Types for Medical Codes",
                "content": "Store ICD-10 and CPT codes as VARCHAR, not TEXT. Use fixed-length codes where possible. Improves join performance and storage efficiency.",
                "category": "data_types",
                "priority": 3
            },
            {
                "title": "Partition Prescriptions by Start Date",
                "content": "Prescription tables grow rapidly. Partition by start_date and cluster by patient_id for efficient retrieval of active medications.",
                "category": "partitioning",
                "priority": 2
            },
            {
                "title": "Use Semi-Joins for Existence Checks",
                "content": "For 'patients with at least one diagnosis' type queries, use EXISTS or semi-joins instead of DISTINCT + JOIN. More efficient for large datasets.",
                "category": "join_optimization",
                "priority": 2
            },
            {
                "title": "Batch Load Lab Results by Test Type",
                "content": "When loading lab results, batch by test_type to maintain micro-partition locality. Improves query performance for lab analytics dashboards.",
                "category": "data_loading",
                "priority": 3
            }
        ]

        for p in practices:
            self.add_best_practice(
                content=p["content"],
                title=p["title"],
                category=p["category"],
                priority=p["priority"],
                source="healthcare_seed"
            )

        logger.info(f"Seeded {len(practices)} healthcare best practices")

    def seed_common_patterns(self):
        """Seed common anti-patterns as patterns index."""
        from app.core.healthcare_dummy_data import HealthcareDummyData

        patterns = HealthcareDummyData.get_anti_patterns()
        for i, p in enumerate(patterns):
            self.add_pattern(
                pattern_text=p["template"],
                pattern_id=f"pattern_{p['name']}",
                optimization_type=p["name"],
                success_rate=0.7,
                avg_savings=(p["savings_range"][0] + p["savings_range"][1]) / 2
            )

        logger.info(f"Seeded {len(patterns)} query patterns")


# Global singleton
knowledge_manager = KnowledgeManager()
