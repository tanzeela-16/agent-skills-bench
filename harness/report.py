import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sys

NAME = sys.argv[1] if len(sys.argv) > 1 else "test"
SUFFIX = "" if NAME == "test" else f"_{NAME}"

N_BOOT = 5000
rng = np.random.default_rng(0)

data = json.load(open(f"results/results{SUFFIX}.json", encoding="utf-8"))
meta, runs = data["meta"], data["runs"]
labels, pair_ids = meta["labels"], meta["pair_ids"]

pids = sorted(set(pair_ids))
index = {p: i for i, p in enumerate(pids)}
P = len(pids)

# Resample whole pairs (a vulnerable function and its fix belong together).
# The same resamples are used for every run, so differences are paired.
idx = rng.integers(0, P, size=(N_BOOT, P))


def per_pair(preds):
    n_items = np.zeros(P)
    n_correct = np.zeros(P)
    vuln_ok = np.zeros(P, bool)
    fixed_ok = np.zeros(P, bool)
    for y, pid, p in zip(labels, pair_ids, preds):
        i = index[pid]
        ok = (p is not None) and (p == y)
        n_items[i] += 1
        n_correct[i] += ok
        if y:
            vuln_ok[i] = ok
        else:
            fixed_ok[i] = ok
    return n_items, n_correct, (vuln_ok & fixed_ok).astype(float)


def ci(x):
    lo, hi = np.percentile(x, [2.5, 97.5])
    return float(lo), float(hi)


stats = {}
for r in runs:
    n_items, n_correct, pair_ok = per_pair(r["preds"])
    acc_b = n_correct[idx].sum(1) / n_items[idx].sum(1)
    pair_b = pair_ok[idx].mean(1)
    stats[(r["model"], r["skill"])] = {
        "acc": n_correct.sum() / n_items.sum(), "acc_ci": ci(acc_b), "acc_b": acc_b,
        "pair": pair_ok.mean(), "pair_ci": ci(pair_b), "pair_b": pair_b,
    }

models = []
for r in runs:
    if r["model"] not in models:
        models.append(r["model"])
short = lambda m: m.split("/")[-1]

lines = [f"Pairs: {P}  |  95% bootstrap CIs, {N_BOOT} resamples (resampling whole pairs)", ""]
lines.append("| Model | Skill | Accuracy (95% CI) | Pair accuracy (95% CI) |")
lines.append("|---|---|---|---|")
for m in models:
    for sk in (False, True):
        s = stats.get((m, sk))
        if s:
            lines.append(
                f"| {short(m)} | {'yes' if sk else 'no'} "
                f"| {s['acc']:.1%} ({s['acc_ci'][0]:.1%}-{s['acc_ci'][1]:.1%}) "
                f"| {s['pair']:.1%} ({s['pair_ci'][0]:.1%}-{s['pair_ci'][1]:.1%}) |"
            )

lines += ["", "Effect of the skill (skill minus baseline):", ""]
lines.append("| Model | Metric | Change (95% CI) | Verdict |")
lines.append("|---|---|---|---|")
for m in models:
    base, sk = stats.get((m, False)), stats.get((m, True))
    if not (base and sk):
        continue
    for name, key in (("Accuracy", "acc"), ("Pair accuracy", "pair")):
        d = sk[key + "_b"] - base[key + "_b"]
        lo, hi = ci(d)
        point = sk[key] - base[key]
        if lo > 0:
            verdict = "improved"
        elif hi < 0:
            verdict = "worse"
        else:
            verdict = "no detectable effect"
        lines.append(f"| {short(m)} | {name} | {point:+.1%} ({lo:+.1%} to {hi:+.1%}) | {verdict} |")

text = "\n".join(lines)
print(text)
open(f"results/summary{SUFFIX}.md", "w", encoding="utf-8").write(text + "\n")

# Chart
fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
colors = {False: "#9aa5b1", True: "#2b6cb0"}
names = {False: "Baseline", True: "With skill"}
width = 0.36
for ax, key, title, chance in (
    (axes[0], "acc", "Accuracy", 0.5),
    (axes[1], "pair", "Pair accuracy (vulnerable flagged AND fix cleared)", 0.25),
):
    for sk in (False, True):
        xs, vals, errlo, errhi = [], [], [], []
        for i, m in enumerate(models):
            s = stats.get((m, sk))
            if s:
                xs.append(i + (width / 2 if sk else -width / 2))
                vals.append(s[key])
                errlo.append(s[key] - s[key + "_ci"][0])
                errhi.append(s[key + "_ci"][1] - s[key])
        if xs:
            ax.bar(xs, vals, width, yerr=[errlo, errhi], capsize=4,
                   color=colors[sk], label=names[sk])
            for x, v, h in zip(xs, vals, errhi):
                ax.text(x, v + h + 0.015, f"{v:.0%}", ha="center", fontsize=9)
    ax.axhline(chance, color="gray", linestyle="--", linewidth=1,
               label=f"Random guessing ({chance:.0%})")
    ax.set_xticks(range(len(models)))
    ax.set_xticklabels([short(m) for m in models])
    ax.set_ylim(0, 1)
    ax.set_title(title, fontsize=10)
    ax.legend(fontsize=8, loc="upper right")
fig.suptitle(f"security-audit skill on the {NAME} set ({P} pairs); bars show 95% bootstrap CI")
fig.tight_layout()
fig.savefig(f"results/chart{SUFFIX}.png", dpi=150)
print("\nSaved results/chart.png and results/summary.md")