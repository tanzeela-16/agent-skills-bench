import json
from harness.runner import call, parse, FORMAT

rows = [json.loads(l) for l in open("datasets/security_audit.jsonl", encoding="utf-8")][:3]
for r in rows:
    out = call(f"You are a code security reviewer. {FORMAT}", r["code"], "openai/gpt-oss-20b")
    print(r["vulnerable"], "->", repr(out), parse(out))