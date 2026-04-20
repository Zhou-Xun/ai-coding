#!/usr/bin/env python3
"""Minimal MCP SQLite server using Python stdlib sqlite3."""

import sqlite3
import sys
import json
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent

DB_PATH = sys.argv[1] if len(sys.argv) > 1 else "demo.db"
app = Server("sqlite")


def _dict_factory(cursor, row):
    return {col[0]: row[idx] for idx, col in enumerate(cursor.description)}


@app.call_tool()
async def call_tool(name: str, arguments: dict):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = _dict_factory
    cur = conn.cursor()
    try:
        if name == "query":
            sql = arguments["sql"]
            values = arguments.get("values", [])
            cur.execute(sql, values)
            if sql.strip().upper().startswith("SELECT") or sql.strip().upper().startswith("PRAGMA"):
                rows = cur.fetchall()
                return [TextContent(type="text", text=json.dumps(rows, ensure_ascii=False, default=str))]
            else:
                conn.commit()
                return [TextContent(type="text", text=json.dumps({"changes": cur.rowcount}, ensure_ascii=False))]

        elif name == "list_tables":
            cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
            rows = cur.fetchall()
            return [TextContent(type="text", text=json.dumps(rows, ensure_ascii=False))]

        elif name == "get_table_schema":
            table = arguments["table"]
            cur.execute(f"PRAGMA table_info({table})")
            rows = cur.fetchall()
            return [TextContent(type="text", text=json.dumps(rows, ensure_ascii=False))]

        else:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]
    except Exception as e:
        return [TextContent(type="text", text=f"Error: {e}")]
    finally:
        conn.close()


@app.list_tools()
async def list_tools() -> list:
    from mcp.types import Tool
    return [
        Tool(name="query", description="Execute a SQL query", inputSchema={
            "type": "object",
            "properties": {
                "sql": {"type": "string"},
                "values": {"type": "array", "items": {}}
            },
            "required": ["sql"]
        }),
        Tool(name="list_tables", description="List all tables", inputSchema={"type": "object", "properties": {}}),
        Tool(name="get_table_schema", description="Get table schema", inputSchema={
            "type": "object",
            "properties": {"table": {"type": "string"}},
            "required": ["table"]
        }),
    ]


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
