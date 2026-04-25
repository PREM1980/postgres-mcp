import os
import asyncpg
from dotenv import load_dotenv
from fastmcp import FastMCP

load_dotenv()

mcp = FastMCP("postgres-mcp")
_pool: asyncpg.Pool | None = None


async def get_pool() -> asyncpg.Pool:
    global _pool
    if _pool is None:
        database_url = os.environ.get("DATABASE_URL", "postgresql://localhost:5432/postgres")
        if "://" not in database_url:
            database_url = f"postgresql://{database_url}"
        _pool = await asyncpg.create_pool(database_url)
    return _pool


@mcp.tool()
async def execute_query(query: str) -> list[dict]:
    """Execute a read-only SELECT query and return rows as a list of dicts."""
    if not query.strip().upper().startswith("SELECT"):
        return [{"error": "Only SELECT queries are allowed"}]
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(query)
        return [dict(row) for row in rows]


@mcp.tool()
async def list_tables(schema: str = "public") -> list[str]:
    """List all tables in the given schema."""
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = $1 AND table_type = 'BASE TABLE' "
            "ORDER BY table_name",
            schema,
        )
        return [row["table_name"] for row in rows]


@mcp.tool()
async def describe_table(table: str, schema: str = "public") -> list[dict]:
    """Return columns with name, type, nullable, and default for a table."""
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT column_name, data_type, is_nullable, column_default "
            "FROM information_schema.columns "
            "WHERE table_schema = $1 AND table_name = $2 "
            "ORDER BY ordinal_position",
            schema,
            table,
        )
        return [dict(row) for row in rows]


@mcp.tool()
async def list_schemas() -> list[str]:
    """List all schemas in the database."""
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT schema_name FROM information_schema.schemata "
            "ORDER BY schema_name"
        )
        return [row["schema_name"] for row in rows]


if __name__ == "__main__":
    mcp.run()
