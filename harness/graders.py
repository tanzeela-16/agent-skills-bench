from collections import defaultdict

def score(rows, preds):
    """preds: True / False / None (None = unparseable, counted as wrong)."""
    n = len(rows)
    n_vuln = sum(r["vulnerable"] for r in rows)
    tp = fp = tn = fn = errs = 0
    pairs = defaultdict(dict)
    for r, p in zip(rows, preds):
        pairs[r["pair_id"]][r["vulnerable"]] = p
        if p is None:
            errs += 1
        elif r["vulnerable"] and p:
            tp += 1
        elif r["vulnerable"]:
            fn += 1
        elif p:
            fp += 1
        else:
            tn += 1
    pair_ok = sum(1 for d in pairs.values() if d.get(True) is True and d.get(False) is False)
    return {
        "accuracy": (tp + tn) / n,
        "precision": tp / (tp + fp) if tp + fp else 0.0,
        "recall": tp / n_vuln if n_vuln else 0.0,
        "pair_accuracy": pair_ok / len(pairs),   # flags the vulnerable one AND clears the fixed one
        "flag_rate": (tp + fp) / n,              # how often it says "vulnerable" at all
        "parse_error_rate": errs / n,
        "tp": tp, "fp": fp, "tn": tn, "fn": fn,
    }