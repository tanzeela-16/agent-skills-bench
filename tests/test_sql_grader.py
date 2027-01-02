import sqlite3
from sql_grader import connect, run_query, norm, grade, extract_sql


def make_db(tmp_path):
    p = tmp_path / "t.db"
    con = sqlite3.connect(p)
    con.executescript("CREATE TABLE t (id INTEGER PRIMARY KEY, v INTEGER); CREATE INDEX i ON t(v);")
    con.executemany("INSERT INTO t (v) VALUES (?)", [(i % 50,) for i in range(5000)])
    con.commit()
    con.close()
    return connect(p)


def baseline(conn, sql):
    rows, cost = run_query(conn, sql)
    return norm(rows), cost


def test_extract_sql_strips_fences_and_semicolon():
    assert extract_sql("```sql\nSELECT 1;\n```") == "SELECT 1"


def test_same_query_is_same(tmp_path):
    conn = make_db(tmp_path)
    q = "SELECT id FROM t WHERE v = 7"
    rows, cost = baseline(conn, q)
    assert grade(conn, q, rows, cost)["status"] == "same"


def test_faster_equivalent_is_improved(tmp_path):
    conn = make_db(tmp_path)
    rows, cost = baseline(conn, "SELECT id FROM t WHERE v + 0 = 7")
    assert grade(conn, "SELECT id FROM t WHERE v = 7", rows, cost)["status"] == "improved"


def test_different_rows_is_wrong(tmp_path):
    conn = make_db(tmp_path)
    rows, cost = baseline(conn, "SELECT id FROM t WHERE v = 7")
    assert grade(conn, "SELECT id FROM t WHERE v = 8", rows, cost)["status"] == "wrong"


def test_writes_and_multiple_statements_are_rejected(tmp_path):
    conn = make_db(tmp_path)
    rows, cost = baseline(conn, "SELECT id FROM t WHERE v = 7")
    assert grade(conn, "DROP TABLE t", rows, cost)["status"] == "invalid"
    assert grade(conn, "SELECT 1; DROP TABLE t", rows, cost)["status"] == "invalid"