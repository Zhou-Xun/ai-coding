#!/usr/bin/env python3
"""Reverse engineer a SQLite database into a Mermaid ER diagram."""

import sqlite3
import sys
import re


def to_snake(name: str) -> str:
    return re.sub(r'(?<!^)(?=[A-Z])', '_', name).lower()


def get_tables(conn: sqlite3.Connection) -> list[str]:
    cur = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
    )
    return [row[0] for row in cur.fetchall()]


def get_columns(conn: sqlite3.Connection, table: str) -> list[dict]:
    cur = conn.execute(f"PRAGMA table_info({table})")
    cols = []
    for row in cur.fetchall():
        cols.append({
            "cid": row[0],
            "name": row[1],
            "type": row[2].lower() if row[2] else "text",
            "notnull": row[3],
            "default": row[4],
            "pk": row[5],
        })
    return cols


def get_fks(conn: sqlite3.Connection, table: str) -> list[dict]:
    cur = conn.execute(f"PRAGMA foreign_key_list({table})")
    fks = []
    for row in cur.fetchall():
        fks.append({
            "id": row[0],
            "seq": row[1],
            "table": row[2],
            "from": row[3],
            "to": row[4],
            "on_update": row[5],
            "on_delete": row[6],
            "match": row[7],
        })
    return fks


def get_unique_indexes(conn: sqlite3.Connection, table: str) -> list[str]:
    """Return names of UNIQUE indexes (including autoindex from UNIQUE constraint, excluding PK)."""
    cur = conn.execute(f"PRAGMA index_list({table})")
    idx_names = []
    for row in cur.fetchall():
        name, is_unique, origin = row[1], row[2], row[3]
        # origin 'pk' = PRIMARY KEY autoindex, skip it (PK already handled)
        # origin 'u'  = UNIQUE constraint autoindex
        # origin 'c'  = CREATE INDEX / CREATE UNIQUE INDEX
        if is_unique and origin != "pk":
            idx_names.append(name)
    return idx_names


def build_erd(db_path: str) -> str:
    conn = sqlite3.connect(db_path)
    tables = get_tables(conn)

    lines = ["```mermaid", "erDiagram"]

    # 1. Render entities
    for table in tables:
        cols = get_columns(conn, table)
        lines.append(f"    {table.upper()} {{")
        for col in cols:
            flags = []
            if col["pk"]:
                flags.append("PK")
            # Check if this column is a FK
            fks = get_fks(conn, table)
            for fk in fks:
                if fk["from"] == col["name"]:
                    flags.append("FK")
                    break
            if col["notnull"]:
                flags.append("NN")
            flag_str = " ".join(flags)
            dtype = col["type"].lower()
            lines.append(f"        {dtype} {col['name']} {flag_str}")
        lines.append("    }")

    lines.append("")

    # 2. Render relationships
    # Collect all FK relationships, deduplicate by (from_table, to_table)
    seen = set()
    for table in tables:
        fks = get_fks(conn, table)
        # Group FKs by id (composite FKs share same id)
        groups: dict[int, list[dict]] = {}
        for fk in fks:
            groups.setdefault(fk["id"], []).append(fk)

        for fk_id, group in groups.items():
            to_table = group[0]["table"]

            # Determine cardinality
            # Default: from_table }o--|| to_table  (N:1)
            # If from column has UNIQUE constraint → 1:1
            from_col = group[0]["from"]
            unique_cols = set()
            for idx_name in get_unique_indexes(conn, table):
                cur = conn.execute(f"PRAGMA index_info({idx_name})")
                idx_cols = [r[2] for r in cur.fetchall()]
                if len(idx_cols) == 1:
                    unique_cols.add(idx_cols[0])

            if from_col in unique_cols:
                cardinality = "||--||"
            else:
                cardinality = "}o--||"

            key = (table, to_table, fk_id)
            if key not in seen:
                seen.add(key)
                label = group[0].get("from", "ref")
                lines.append(f"    {table.upper()} {cardinality} {to_table.upper()} : {label}")

    lines.append("```")
    conn.close()
    return "\n".join(lines)


if __name__ == "__main__":
    db = sys.argv[1] if len(sys.argv) > 1 else "demo.db"
    print(build_erd(db))
