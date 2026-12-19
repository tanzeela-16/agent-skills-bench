import json, random
from datasets import load_dataset

random.seed(42)  # makes your sample reproducible
ds = load_dataset("ayshajavd/code-security-vulnerability-dataset", split="test")

# keep one language and short snippets
ds = ds.filter(lambda x: x["language"] == "Python" and len(x["code"]) < 1500)

vuln = [r for r in ds if r["is_vulnerable"]]
safe = [r for r in ds if not r["is_vulnerable"]]
print(len(vuln), "vulnerable,", len(safe), "safe available")

sample = random.sample(vuln, min(25, len(vuln))) + random.sample(safe, min(25, len(safe)))
random.shuffle(sample)

with open("datasets/security_audit.jsonl", "w", encoding="utf-8") as f:
    for i, r in enumerate(sample):
        f.write(json.dumps({
            "id": i,
            "code": r["code"],
            "vulnerable": bool(r["is_vulnerable"]),
            "cwe": r["cwe_id"] if r["is_vulnerable"] else None,
        }) + "\n")
print("Wrote datasets/security_audit.jsonl")