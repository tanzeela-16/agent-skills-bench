import json, random
from collections import defaultdict
from huggingface_hub import hf_hub_download

random.seed(42)
path = hf_hub_download("colin/PrimeVul", "primevul_test_paired.jsonl", repo_type="dataset")
rows = [json.loads(l) for l in open(path, encoding="utf-8")]
print("Fields:", list(rows[0].keys()))

# group by fixing commit, keep complete vulnerable/fixed pairs only
groups = defaultdict(list)
for r in rows:
    groups[(r["project"], r["commit_id"])].append(r)

pairs = []
for g in groups.values():
    v = [r for r in g if r["target"] == 1]
    b = [r for r in g if r["target"] == 0]
    if len(v) == 1 and len(b) == 1 and max(len(v[0]["func"]), len(b[0]["func"])) < 2500:
        pairs.append((v[0], b[0]))

print(len(pairs), "short complete pairs available")
random.shuffle(pairs)
test_pairs, dev_pairs = pairs[:40], pairs[40:70]

def dump(chosen, path):
    out = []
    for pid, (v, b) in enumerate(chosen):
        for r in (v, b):
            out.append({"id": len(out), "pair_id": pid, "code": r["func"],
                        "vulnerable": bool(r["target"]), "project": r["project"],
                        "cve": r.get("cve"), "cwe": r.get("cwe")})
    random.shuffle(out)
    with open(path, "w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r) + "\n")
    print("Wrote", len(out), "samples to", path)

dump(test_pairs, "datasets/primevul_test.jsonl")
dump(dev_pairs, "datasets/primevul_dev.jsonl")