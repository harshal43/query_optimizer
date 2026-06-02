from fastapi import APIRouter, HTTPException
from app.core.schemas import SnowflakeConnection, SnowflakeStatus, QueryHistoryItem
from app.core.healthcare_dummy_data import HealthcareDummyData
from uuid import uuid4
from datetime import datetime

router = APIRouter(prefix="/api/v1/snowflake", tags=["snowflake"])

# Mock connection state
_mock_connections = {}

@router.get("/status")
async def get_status():
    """Get mock Snowflake connection status."""
    return SnowflakeStatus(
        connected=False,
        warehouse="SMALL",
        database="HEALTHCARE_DEMO",
        schema="PUBLIC",
        mock_mode=True
    )

@router.post("/connect")
async def connect(connection: SnowflakeConnection):
    """Mock connect to Snowflake."""
    conn_id = str(uuid4())
    _mock_connections[conn_id] = {
        "warehouse": connection.warehouse,
        "database": connection.database,
        "schema": connection.schema,
        "connected_at": datetime.utcnow()
    }
    return {
        "connection_id": conn_id,
        "status": "connected",
        "warehouse": connection.warehouse,
        "database": connection.database,
        "mock_mode": True
    }

@router.get("/history")
async def get_history(limit: int = 50):
    """Get dummy query history."""
    queries = HealthcareDummyData.generate_history(limit)
    return {
        "queries": queries,
        "total": len(queries),
        "mock_mode": True
    }

@router.get("/schemas")
async def get_schemas():
    """Get all table schemas."""
    schemas = HealthcareDummyData.get_all_schemas()
    return {"schemas": schemas, "mock_mode": True}

@router.get("/schemas/{table_name}")
async def get_table_schema(table_name: str):
    """Get specific table schema."""
    schema = HealthcareDummyData.get_table_schema(table_name)
    return {"schema": schema, "mock_mode": True}
