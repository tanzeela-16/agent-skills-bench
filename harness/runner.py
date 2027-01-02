import os, re, json, time, hashlib
from openai import OpenAI
from graders import score
import sys

client = OpenAI(
    api_key=os.environ["GROQ_API_KEY"],
    base_url="https://api.groq.com/openai/v1",
)

MODELS = ["openai/gpt-oss-20b", "openai/gpt-oss-120b"]
FORMAT = 'Return ONLY JSON: {"vulnerable": true or false}'
DATASETS = {"test": "datasets/primevul_test.jsonl",
            "calibration": "datasets/calibration.jsonl"}
NAME = sys.argv[1] if len(sys.argv) > 1 else "test"
DATA = DATASETS[NAME]
RESULTS = "results/results.json" if NAME == "test" else f"results/results_{NAME}.json"
CACHE_DIR = "results/cache"
os.makedirs(CACHE_DIR, exist_ok=True)


class QuotaReached(Exception):
    pass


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
            if out.strip():
                open(path, "w", encoding="utf-8").write(out)
            time.sleep(1)
            return out
        except Exception as e:
            msg = str(e)
            if "404" in msg or "401" in msg or "model_decommissioned" in msg:
                raise SystemExit(f"Fatal error (check model name or API key): {msg}")
            if "requests per day" in msg or "(RPD)" in msg:
                raise QuotaReached(msg)
            print(f"retry {attempt+1}: {msg}")
            time.sleep(2 ** attempt)
    raise RuntimeError("Request failed after retries")


def parse(output):
    m = re.search(r"\{.*?\}", output, re.S)
    try:
        return bool(json.loads(m.group(0))["vulnerable"])
    except Exception:
        return None


def evaluate(rows, model, skill_text=None):
    system = f"You are a code security reviewer. {FORMAT}"
    if skill_text:
        system += "\n\n" + skill_text
    preds = [parse(call(system, r["code"], model)) for r in rows]
    return {"model": model, "skill": bool(skill_text), **score(rows, preds), "preds": preds}


def save(rows, runs):
    os.makedirs("results", exist_ok=True)
    meta = {
        "data": DATA,
        "labels": [r["vulnerable"] for r in rows],
        "pair_ids": [r["pair_id"] for r in rows],
    }
    with open(RESULTS, "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "runs": runs}, f, indent=1)


if __name__ == "__main__":
    rows = [json.loads(l) for l in open(DATA, encoding="utf-8")]
    skill = open("skills/security-audit/SKILL.md", encoding="utf-8").read()
    runs = []
    for m in MODELS:
        for s in (None, skill):
            tag = f"{m} | {'skill' if s else 'baseline'}"
            try:
                res = evaluate(rows, m, s)
            except QuotaReached:
                print(f"SKIPPED (daily quota reached, rerun later): {tag}")
                continue
            print(tag, {k: (round(v, 3) if isinstance(v, float) else v)
                        for k, v in res.items() if k != "preds"})
            runs.append(res)
            save(rows, runs)
    print(f"\nDone: {len(runs)} of {len(MODELS) * 2} conditions complete.")