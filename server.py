"""Read-only MCP access to a small, versioned Hive data catalog.

The catalog is created separately with ``datasets/catalog_setup.sql``.  The
MCP server intentionally exposes one generic query tool so an LLM can first
discover databases, tables, columns, comments, and table properties before
writing a query.
"""

from __future__ import annotations

import json
import re
from typing import Any

from fastmcp import FastMCP
from pyhive.hive import connect


mcp = FastMCP("customer-orders-catalog-mcp")

HIVE_HOST = "localhost"
HIVE_PORT = 10000
HIVE_DATABASE = "default"
MAX_RETURNED_ROWS = 1000

_ALLOWED_STARTS = ("select", "show")
_FORBIDDEN_TOKENS = re.compile(
    r"\b(?:insert|update|delete|create|drop|alter|truncate|load|export|import|"
    r"msck|analyze|grant|revoke|set|reset|add|compile|lock|unlock|dfs|transform|"
    r"map|reduce)\b",
    re.IGNORECASE,
)


def get_hive_connection():
    """Open a connection to HiveServer2."""
    return connect(host=HIVE_HOST, port=HIVE_PORT, database=HIVE_DATABASE)


def validate_read_only_query(query: str) -> str:
    """Validate the intentionally small SQL surface exposed through MCP."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("A non-empty SQL query is required.")

    statement = query.strip()
    if statement.endswith(";"):
        statement = statement[:-1].rstrip()
    if ";" in statement:
        raise ValueError("Only one SQL statement is allowed; multiple statements are rejected.")
    if "--" in statement or "/*" in statement or "*/" in statement:
        raise ValueError("SQL comments are not allowed in MCP queries.")

    first_keyword = re.match(r"([A-Za-z]+)", statement)
    if not first_keyword or first_keyword.group(1).lower() not in _ALLOWED_STARTS:
        raise ValueError("Only SELECT and SHOW queries are allowed.")
    if first_keyword.group(1).lower() == "select" and _FORBIDDEN_TOKENS.search(statement):
        raise ValueError("The query contains a forbidden or potentially mutating SQL operation.")

    return statement


def json_default(value: Any) -> str:
    """Serialize Hive date/time and decimal values returned by PyHive."""
    return str(value)


@mcp.tool(
    description=(
        "Run one read-only Hive query for catalog discovery and data analysis. "
        "Use SHOW DATABASES, SHOW TABLES, SHOW COLUMNS, SHOW CREATE TABLE, "
        "SHOW TBLPROPERTIES, or SELECT. Inspect the catalog before querying. "
        "Only a single SELECT or SHOW statement is accepted; mutations and "
        "multi-statement input are rejected."
    )
)
def run_read_only_query(query: str) -> str:
    """Execute a validated SELECT or SHOW query and return structured results."""
    try:
        safe_query = validate_read_only_query(query)
    except ValueError as exc:
        return json.dumps({"error": "query_rejected", "message": str(exc)})

    connection = None
    cursor = None
    try:
        connection = get_hive_connection()
        cursor = connection.cursor()
        cursor.execute(safe_query)
        columns = [description[0] for description in (cursor.description or [])]
        fetched_rows = cursor.fetchmany(MAX_RETURNED_ROWS + 1)
        truncated = len(fetched_rows) > MAX_RETURNED_ROWS
        rows = [dict(zip(columns, row)) for row in fetched_rows[:MAX_RETURNED_ROWS]]
        return json.dumps(
            {
                "query": safe_query,
                "database": HIVE_DATABASE,
                "columns": columns,
                "row_count": len(rows),
                "returned_rows": len(rows),
                "truncated": truncated,
                "rows": rows,
            },
            default=json_default,
        )
    except Exception as exc:
        return json.dumps({"error": "database_error", "message": str(exc)})
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8000)
