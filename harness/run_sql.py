import json
from collections import Counter
import numpy as np

from runner import call, QuotaReached, MODELS
from sql_grader import connect, schema_text, run_query, norm, grade, extract_sql
from sql_tasks import TASKS

BASE = ("You are optimizing SQLite queries. Rewrite the given query so it runs faster "
        "while returning exactly the same rows. You cannot change the schema or create "
        "indexes. Return ONLY the rewritten SQL query, with no explanation.")
short = lambda m: m.split("/")[-1]


def validate(conn):
    kept = []
    for t in TASKS:
        rows, cost = run_query(conn, t["sql"])
        ref_rows, ref_cost = run_query(conn, t["ref"])
        ok = norm(rows) == norm(ref_rows) and ref_cost <= cost * 0.8
        print(f"{'keep' if ok else 'DROP':<5}{t['id']:<22} original={cost:>9,}  reference={ref_cost:>9,}")
        if ok:
            kept.append({**t, "base_rows": norm(rows), "base_cost": cost})
    return kept


def summarize(runs):
    rng = np.random.default_rng(0)
    print()
    for r in runs:
        st, cov = r["statuses"], r["covered"]
        c = Counter(st)
        n = len(st)
        broken = c["wrong"] + c["invalid"] + c["timeout"]
        a = sum(s == "improved" for s, k in zip(st, cov) if k)
        b = sum(1 for k in cov if k)
        x = sum(s == "improved" for s, k in zip(st, cov) if not k)
        y = sum(1 for k in cov if not k)
        print(f"{short(r['model']):<13}{'skill' if r['skill'] else 'base':<6}"
              f"improved {c['improved']}/{n} | same {c['same']} | regressed {c['regressed']} | "
              f"broken {broken} | skill-covered {a}/{b} | held-out patterns {x}/{y}")
    print()
    by = {(r["model"], r["skill"]): r for r in runs}
    for m in dict.fromkeys(r["model"] for r in runs):
        bs, sk = by.get((m, False)), by.get((m, True))
        if bs and sk:
            xb = np.array([s == "improved" for s in bs["statuses"]], float)
            xs = np.array([s == "improved" for s in sk["statuses"]], float)
            idx = rng.integers(0, len(xb), (5000, len(xb)))
            d = xs[idx].mean(1) - xb[idx].mean(1)
            lo, hi = np.percentile(d, [2.5, 97.5])
            verdict = "improved" if lo > 0 else "worse" if hi < 0 else "no detectable effect"
            print(f"{short(m)}: skill changes success rate by {xs.mean() - xb.mean():+.0%} "
                  f"(95% CI {lo:+.0%} to {hi:+.0%}) -> {verdict}")


if __name__ == "__main__":
    conn = connect("datasets/shop.db")
    schema = schema_text(conn)
    tasks = validate(conn)
    print(f"\n{len(tasks)} of {len(TASKS)} tasks kept\n")
    skill = open("skills/sql-optimization/SKILL.md", encoding="utf-8").read()
    runs = []
    for m in MODELS:
        for s in (None, skill):
            tag = f"{short(m)} | {'skill' if s else 'baseline'}"
            system = BASE + ("\n\n" + s if s else "")
            statuses, costs = [], []
            try:
                for t in tasks:
                    user = f"Schema:\n{schema}\n\nQuery:\n{t['sql']}"
                    g = grade(conn, extract_sql(call(system, user, m)), t["base_rows"], t["base_cost"])
                    statuses.append(g["status"])
                    costs.append(g["cost"])
            except QuotaReached:
                print(f"SKIPPED (daily quota reached, rerun later): {tag}")
                continue
            runs.append({"model": m, "skill": bool(s), "ids": [t["id"] for t in tasks],
                         "covered": [t["covered"] for t in tasks],
                         "statuses": statuses, "costs": costs})
            json.dump(runs, open("results/results_sql.json", "w"), indent=1)
            print("done:", tag)
    summarize(runs)