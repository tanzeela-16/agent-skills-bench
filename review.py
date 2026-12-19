import json

rows = [json.loads(l) for l in open("datasets/security_audit.jsonl", encoding="utf-8")]
with open("review.txt", "w", encoding="utf-8") as f:
    for r in rows:
        f.write(f"=== id {r['id']} | vulnerable={r['vulnerable']} | cwe={r['cwe']}\n")
        f.write(r["code"] + "\n\n")
print("Wrote review.txt")