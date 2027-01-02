---
name: sql-optimization
description: Rewrite slow SQLite queries to run faster without changing their results
---
# SQL Optimization (SQLite)

Goal: the same rows, less work. Do not change what the query returns.

Check for these patterns:
1. Functions on columns in WHERE (strftime, substr, date, lower on an indexed column)
   prevent index use. Rewrite as a range or equality on the raw column.
2. `(SELECT COUNT(*) ...) > 0` -> `EXISTS (SELECT 1 ...)`.
3. A correlated subquery that computes an aggregate per row -> compute the
   aggregate once in a CTE with GROUP BY, then JOIN it.
4. Remove DISTINCT when the selected columns already include a unique key and
   the joins cannot duplicate rows.

Rules:
- Only rewrite if the result is identical. Do not drop rows, columns or duplicates.
- You cannot add indexes or change the schema. Use the indexes that exist.
- If the query is already efficient, return it unchanged.