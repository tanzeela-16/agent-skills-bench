import os, re, json, time, hashlib
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["GROQ_API_KEY"],
    base_url="https://api.groq.com/openai/v1",
)

MODELS = ["openai/gpt-oss-20b", "openai/gpt-oss-120b"]  # confirm names in your console
FORMAT = 'Return ONLY JSON: {"vulnerable": true or false}'
CACHE_DIR = "results/cache"
os.makedirs(CACHE_DIR, exist_ok=True)

def call(system, code, model, retries=6):
    key = hashlib.sha256(f"{model}|{system}|{code}".encode()).hexdigest()
    path = f"{CACHE_DIR}/{key}.txt"
    if os.path.exists(path):
        return open(path, encoding="utf-8").read()
    for attempt in range(retries):
        try:
            r = client.chat.completions.create(
                model=model, temperature=0, max_tokens=1500,
                reasoning_effort="low",
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": code}],
            )
            out = r.choices[0].message.content or ""
            if out.strip():  # never cache empty answers
                open(path, "w", encoding="utf-8").write(out)
            time.sleep(1)
            return out
        except Exception as e:
            msg = str(e)
            if "404" in msg or "401" in msg or "model_decommissioned" in msg:
                raise SystemExit(f"Fatal error (check model name or API key): {msg}")
            print(f"retry {attempt+1}: {msg}")
            time.sleep(2 ** attempt)
    raise RuntimeError("Request failed after retries")

def parse(output):
    m = re.search(r"\{.*?\}", output, re.S)
    try:
        return bool(json.loads(m.group(0))["vulnerable"]), False
    except Exception:
        return False, True  # parse error

def evaluate(rows, model, skill_text=None):
    system = f"You are a code security reviewer. {FORMAT}"
    if skill_text:
        system += "\n\n" + skill_text
    tp = fp = tn = fn = errs = 0
    for r in rows:
        pred, err = parse(call(system, r["code"], model))
        errs += err
        if r["vulnerable"] and pred: tp += 1
        elif r["vulnerable"] and not pred: fn += 1
        elif not r["vulnerable"] and pred: fp += 1
        else: tn += 1
    n = len(rows)
    return {
        "model": model, "skill": bool(skill_text),
        "accuracy": (tp + tn) / n,
        "precision": tp / (tp + fp) if tp + fp else 0,
        "recall": tp / (tp + fn) if tp + fn else 0,
        "parse_error_rate": errs / n,
        "tp": tp, "fp": fp, "tn": tn, "fn": fn,
    }

if __name__ == "__main__":
    rows = [json.loads(l) for l in open("datasets/security_audit.jsonl", encoding="utf-8")]
    skill = open("skills/security-audit/SKILL.md", encoding="utf-8").read()
    results = []
    for m in MODELS:
        for s in (None, skill):
            res = evaluate(rows, m, s)
            print(res)
            results.append(res)
    json.dump(results, open("results/results.json", "w"), indent=2)