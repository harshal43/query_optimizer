from typing import List, Dict, Any
from datetime import datetime, timedelta
import random
import hashlib

class HealthcareDummyData:
    """Generates realistic healthcare SQL queries with anti-patterns for POC testing."""

    TABLES = [
        "patients", "medical_records", "prescriptions", "lab_results",
        "appointments", "insurance_claims", "procedures", "providers",
        "diagnoses", "medications", "vital_signs", "billing"
    ]

    COLUMNS = {
        "patients": ["patient_id", "first_name", "last_name", "date_of_birth", "gender", "address", "phone", "email", "insurance_id", "registration_date"],
        "medical_records": ["record_id", "patient_id", "visit_date", "diagnosis_code", "notes", "provider_id", "department", "severity_level"],
        "prescriptions": ["prescription_id", "patient_id", "medication_id", "dosage", "frequency", "start_date", "end_date", "prescriber_id"],
        "lab_results": ["result_id", "patient_id", "test_type", "result_value", "reference_range", "test_date", "lab_technician_id", "status"],
        "appointments": ["appointment_id", "patient_id", "provider_id", "appointment_date", "duration_minutes", "status", "department", "notes"],
        "insurance_claims": ["claim_id", "patient_id", "claim_date", "amount", "status", "diagnosis_code", "procedure_code", "approved_amount"],
        "procedures": ["procedure_id", "procedure_name", "cost", "duration_minutes", "department", "requires_anesthesia", "recovery_time_hours"],
        "providers": ["provider_id", "first_name", "last_name", "specialty", "department", "license_number", "years_experience", "is_active"],
        "diagnoses": ["diagnosis_id", "patient_id", "diagnosis_code", "diagnosis_date", "severity", "is_chronic", "follow_up_required"],
        "medications": ["medication_id", "medication_name", "generic_name", "category", "unit_cost", "requires_prescription"],
        "vital_signs": ["vital_id", "patient_id", "recorded_at", "blood_pressure", "heart_rate", "temperature", "respiratory_rate", "oxygen_saturation"],
        "billing": ["bill_id", "patient_id", "service_date", "service_code", "amount", "insurance_coverage", "patient_responsibility", "payment_status"]
    }

    ANTI_PATTERNS = [
        {
            "name": "select_star",
            "description": "SELECT * instead of specific columns",
            "template": "SELECT * FROM {table}",
            "savings_range": (15, 35)
        },
        {
            "name": "missing_where",
            "description": "No WHERE clause on large table",
            "template": "SELECT {columns} FROM {table}",
            "savings_range": (40, 70)
        },
        {
            "name": "missing_limit",
            "description": "No LIMIT on exploration query",
            "template": "SELECT {columns} FROM {table} WHERE {condition}",
            "savings_range": (60, 85)
        },
        {
            "name": "subquery_in_select",
            "description": "Correlated subquery in SELECT clause",
            "template": "SELECT p.patient_id, p.first_name, (SELECT COUNT(*) FROM medical_records mr WHERE mr.patient_id = p.patient_id) AS record_count FROM patients p",
            "savings_range": (20, 40)
        },
        {
            "name": "implicit_cross_join",
            "description": "Implicit cross join without proper ON clause",
            "template": "SELECT * FROM patients p, medical_records mr WHERE p.patient_id = mr.patient_id AND p.registration_date > '2023-01-01'",
            "savings_range": (25, 45)
        },
        {
            "name": "string_in_where",
            "description": "String operations in WHERE clause",
            "template": "SELECT * FROM patients WHERE UPPER(last_name) LIKE '%SMITH%'",
            "savings_range": (10, 25)
        },
        {
            "name": "no_partition_filter",
            "description": "Missing partition filter on date column",
            "template": "SELECT {columns} FROM {table} WHERE {non_date_condition}",
            "savings_range": (30, 55)
        },
        {
            "name": "nested_subqueries",
            "description": "Deeply nested subqueries instead of CTEs",
            "template": "SELECT * FROM (SELECT * FROM (SELECT patient_id, COUNT(*) FROM medical_records GROUP BY patient_id HAVING COUNT(*) > 5) sub1) sub2",
            "savings_range": (15, 30)
        },
        {
            "name": "missing_clustering",
            "description": "Query on unclustered large table",
            "template": "SELECT {columns} FROM {table} WHERE {condition} ORDER BY {order_col}",
            "savings_range": (20, 40)
        },
        {
            "name": "wrong_warehouse",
            "description": "Simple query on oversized warehouse",
            "template": "SELECT patient_id, first_name FROM patients WHERE patient_id = 'P-12345'",
            "savings_range": (50, 80)
        }
    ]

    OPTIMIZED_TEMPLATES = {
        "select_star": "SELECT {specific_columns} FROM {table}",
        "missing_where": "SELECT {columns} FROM {table} WHERE {date_condition} AND {condition}",
        "missing_limit": "SELECT {columns} FROM {table} WHERE {condition} LIMIT 100",
        "subquery_in_select": "SELECT p.patient_id, p.first_name, mr.record_count FROM patients p LEFT JOIN (SELECT patient_id, COUNT(*) AS record_count FROM medical_records GROUP BY patient_id) mr ON p.patient_id = mr.patient_id",
        "implicit_cross_join": "SELECT {columns} FROM patients p INNER JOIN medical_records mr ON p.patient_id = mr.patient_id WHERE p.registration_date > '2023-01-01'",
        "string_in_where": "SELECT {columns} FROM patients WHERE last_name = 'Smith'",
        "no_partition_filter": "SELECT {columns} FROM {table} WHERE {date_condition} AND {condition}",
        "nested_subqueries": "WITH patient_record_counts AS (SELECT patient_id, COUNT(*) AS record_count FROM medical_records GROUP BY patient_id HAVING COUNT(*) > 5) SELECT * FROM patient_record_counts",
        "missing_clustering": "SELECT {columns} FROM {table} WHERE {condition} ORDER BY {order_col}",
        "wrong_warehouse": "SELECT patient_id, first_name FROM patients WHERE patient_id = 'P-12345'"
    }

    @classmethod
    def generate_query(cls, pattern_name: str = None) -> Dict[str, Any]:
        """Generate a single healthcare query with anti-pattern."""
        if pattern_name is None:
            pattern = random.choice(cls.ANTI_PATTERNS)
        else:
            pattern = next(p for p in cls.ANTI_PATTERNS if p["name"] == pattern_name)

        table = random.choice(cls.TABLES)
        columns = cls.COLUMNS.get(table, ["*"])
        specific_cols = ", ".join(columns[:random.randint(3, min(6, len(columns)))])

        # Build query
        query = pattern["template"].format(
            table=table,
            columns=specific_cols,
            specific_columns=specific_cols,
            condition=f"{columns[0]} IS NOT NULL" if len(columns) > 1 else "1=1",
            date_condition=f"created_at >= '2024-01-01'" if "date" in str(columns).lower() else "visit_date >= '2024-01-01'",
            non_date_condition=f"{columns[0]} IS NOT NULL" if len(columns) > 1 else "1=1",
            order_col=columns[0] if columns else "id"
        )

        # Generate optimized version
        optimized = cls.OPTIMIZED_TEMPLATES.get(pattern["name"], query).format(
            table=table,
            columns=specific_cols,
            specific_columns=specific_cols,
            condition=f"{columns[0]} IS NOT NULL" if len(columns) > 1 else "1=1",
            date_condition=f"created_at >= '2024-01-01'" if "date" in str(columns).lower() else "visit_date >= '2024-01-01'",
            order_col=columns[0] if columns else "id"
        )

        # Estimate credits
        min_save, max_save = pattern["savings_range"]
        savings_pct = random.uniform(min_save, max_save)
        original_credits = round(random.uniform(2.0, 15.0), 2)
        optimized_credits = round(original_credits * (1 - savings_pct / 100), 2)

        return {
            "id": f"Q-{hashlib.md5(query.encode()).hexdigest()[:8].upper()}",
            "query_text": query,
            "optimized_query": optimized,
            "anti_pattern": pattern["name"],
            "anti_pattern_description": pattern["description"],
            "original_credits": original_credits,
            "optimized_credits": optimized_credits,
            "savings_percent": round(savings_pct, 1),
            "warehouse": random.choice(["XSMALL", "SMALL", "MEDIUM", "LARGE"]),
            "duration_ms": random.randint(500, 30000),
            "status": random.choice(["SUCCESS", "SUCCESS", "SUCCESS", "PARTIAL"]),
            "executed_at": datetime.now() - timedelta(days=random.randint(0, 90), hours=random.randint(0, 23))
        }

    @classmethod
    def generate_history(cls, count: int = 50) -> List[Dict[str, Any]]:
        """Generate query history for mock Snowflake connector."""
        queries = []
        for _ in range(count):
            queries.append(cls.generate_query())
        return sorted(queries, key=lambda x: x["executed_at"], reverse=True)

    @classmethod
    def get_anti_patterns(cls) -> List[Dict[str, Any]]:
        """Return all anti-patterns for knowledge base seeding."""
        return cls.ANTI_PATTERNS

    @classmethod
    def get_table_schema(cls, table_name: str) -> Dict[str, Any]:
        """Return schema for a specific table."""
        return {
            "table_name": table_name,
            "columns": cls.COLUMNS.get(table_name, []),
            "estimated_rows": random.randint(10000, 5000000),
            "size_gb": round(random.uniform(0.5, 500.0), 2)
        }

    @classmethod
    def get_all_schemas(cls) -> List[Dict[str, Any]]:
        """Return all table schemas."""
        return [cls.get_table_schema(t) for t in cls.TABLES]


# Pre-generated sample queries for quick testing
SAMPLE_QUERIES = [
    """SELECT * FROM patients WHERE registration_date > '2024-01-01'""",
    """SELECT p.patient_id, p.first_name, p.last_name, COUNT(mr.record_id) FROM patients p LEFT JOIN medical_records mr ON p.patient_id = mr.patient_id GROUP BY p.patient_id, p.first_name, p.last_name""",
    """SELECT * FROM lab_results WHERE test_type = 'BLOOD_GLUCOSE' AND result_value > 140 ORDER BY test_date DESC""",
    """SELECT patient_id, (SELECT COUNT(*) FROM prescriptions WHERE patient_id = patients.patient_id) AS rx_count FROM patients WHERE last_name LIKE 'S%'""",
    """SELECT * FROM insurance_claims ic, patients p WHERE ic.patient_id = p.patient_id AND ic.claim_date >= '2024-01-01'""",
    """SELECT DISTINCT medication_name, generic_name, category FROM medications ORDER BY category, medication_name""",
    """SELECT patient_id, blood_pressure, heart_rate, temperature FROM vital_signs WHERE recorded_at >= '2024-06-01' AND oxygen_saturation < 95""",
    """SELECT b.patient_id, SUM(b.amount) AS total_billed, AVG(b.insurance_coverage) AS avg_coverage FROM billing b WHERE b.payment_status = 'PENDING' GROUP BY b.patient_id HAVING SUM(b.amount) > 10000""",
]
