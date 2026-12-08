# Customer Orders Hive MCP Server

This project is an educational example of exposing a small, versioned Hive
catalog to an LLM through MCP. The model is expected to discover the catalog
and its metadata before writing SQL; the server does not contain one MCP tool
per business question.

## Data model

The setup script creates two tables in Hive's `default` database:

- `customers` contains multiple versions of a logical customer. Its logical
  identifier is `customer_id`; `customer_version` identifies a row version and
  `is_current` identifies the latest version.
- `orders` uses `buyer_id` instead of `customer_id`, making the customer join
  discoverable from comments and table properties rather than from identical
  column names.

The metadata also documents the recommended current-snapshot join and the
temporal join for historical analysis.

## Setup

Requirements: Python 3, a running HiveServer2 on `localhost:10000`, and a Hive
CLI or Beeline client.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run `datasets/catalog_setup.sql` with Beeline or the Hive CLI. It drops and
recreates only the two demo tables, then inserts the sample data.

Start the MCP server:

```powershell
python .\server.py
```

The MCP endpoint is `http://127.0.0.1:8000/mcp`. Configure it using the
included `mcp.json`.

## Discovery workflow

The MCP tool is `run_read_only_query`. An LLM can progressively issue queries
such as:

```sql
SHOW DATABASES;
SHOW TABLES;
SHOW COLUMNS FROM customers;
SHOW CREATE TABLE customers;
SHOW TBLPROPERTIES customers;
```

The server accepts only one `SELECT` or `SHOW` statement. It rejects
multi-statement input, comments, and mutation or administrative operations
such as `INSERT`, `DELETE`, `CREATE`, `DROP`, `ALTER`, and `TRUNCATE`.

After discovering the metadata, the LLM can write general-purpose analytical
queries, including joins, aggregations, filters, and version-aware counts.
