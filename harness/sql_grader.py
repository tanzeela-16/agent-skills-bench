import re
import sqlite3
from collections import Counter
from pathlib import Path

STEP = 100  # cost is counted in SQLite VM steps, sampled every 100 steps


def connect(path):
    """Read-only connection: a rewrite can never modify the database."""
    return sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)


def schema_text(conn):
    rows = conn.execute(
        "SELECT sql FROM sqlite_master WHERE sql IS NOT NULL "
        "AND name NOT LIKE 'sqlite_%' ORDER BY type DESC, name").fetchall()
    return "\n".join(r[0] + ";" for r in rows)


def run_query(conn, sql, max_cost=None):
    counter = [0]

    def handler():
        counter[0] += 1
        return 1 if (max_cost is not None and counter[0] * STEP > max_cost) else 0

    conn.set_progress_handler(handler, STEP)
    try:
        rows = conn.execute(sql).fetchall()
    finally:
        conn.set_progress_handler(None, 0)
    return rows, counter[0] * STEP


def norm(rows):
    """Compare results as multisets, so row order does not matter."""
    return Counter(tuple(round(v, 6) if isinstance(v, float) else v for v in r) for r in rows)


def extract_sql(text):
    m = re.search(r"```(?:sql)?\s*(.*?)```", text, re.S | re.I)
    return (m.group(1) if m else text).strip().rstrip(";").strip()


def grade(conn, candidate, base_rows, base_cost, margin=0.2):
    if not candidate or not re.match(r"(?is)^\s*(select|with)\b", candidate):
        return {"status": "invalid", "cost": None}
    try:
        rows, cost = run_query(conn, candidate, max_cost=max(base_cost, 1) * 20)
    except sqlite3.OperationalError as e:
        return {"status": "timeout" if "interrupt" in str(e) else "invalid", "cost": None}
    except sqlite3.Error:
        return {"status": "invalid", "cost": None}
    if norm(rows) != base_rows:
        return {"status": "wrong", "cost": cost}
    ratio = cost / base_cost if base_cost else 1.0
    if ratio <= 1 - margin:
        status = "improved"
    elif ratio >= 1 + margin:
        status = "regressed"
    else:
        status = "same"
    return {"status": status, "cost": cost}