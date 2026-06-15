"""Produce a slope-classification heatmap and markdown tables for the report."""
import pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from analyze import PRETTY, ERROR_LABELS, VERIFIABLE_MAX, BEYOND_HUMAN_MIN

slopes = pd.read_csv("results/slopes.csv")
curves = pd.read_csv("results/curves.csv")
extra = pd.read_csv("results/extrapolation.csv")

models = ["gpt-4.1-mini", "gpt-4.1", "gemini-2.5-flash", "claude-sonnet-4.5"]
models = [m for m in models if m in slopes.model.unique()]

# ---- classification heatmap (slope magnitude, annotated GROW/STABLE) ----
fig, ax = plt.subplots(figsize=(10, 7))
M = np.full((len(ERROR_LABELS), len(models)), np.nan)
ann = [["" for _ in models] for _ in ERROR_LABELS]
for i, et in enumerate(ERROR_LABELS):
    for j, mod in enumerate(models):
        r = slopes[(slopes.error_type == et) & (slopes.model == mod)]
        if r.empty:
            continue
        s = r.slope.values[0]; cls = r["class"].values[0]
        M[i, j] = s
        tag = {"GROWING": "▲", "SHRINKING": "▼", "STABLE": "■"}[cls]
        ann[i][j] = f"{tag}\n{s:+.3f}"
im = ax.imshow(M, cmap="RdYlGn_r", vmin=-0.05, vmax=0.12, aspect="auto")
ax.set_xticks(range(len(models))); ax.set_xticklabels(models, rotation=20, ha="right")
ax.set_yticks(range(len(ERROR_LABELS))); ax.set_yticklabels([PRETTY[e] for e in ERROR_LABELS])
for i in range(len(ERROR_LABELS)):
    for j in range(len(models)):
        if not np.isnan(M[i, j]):
            ax.text(j, i, ann[i][j], ha="center", va="center", fontsize=8)
ax.set_title("Error-rate growth slope vs log2(length)\n▲=GROWING ■=STABLE ▼=SHRINKING (Holm-corrected, α=0.05)")
fig.colorbar(im, label="slope (Δ error per doubling of length)")
fig.tight_layout(); fig.savefig("figures/classification_heatmap.png", dpi=130); plt.close(fig)

# ---- model length-robustness: error at small vs large length ----
fig, ax = plt.subplots(figsize=(9, 5))
small_n = 80;
rob = []
for mod in models:
    sub = curves[curves.model == mod]
    big_n = sub.n_records.max()
    for et in ERROR_LABELS:
        s = sub[(sub.error_type == et) & (sub.n_records == small_n)]
        b = sub[(sub.error_type == et) & (sub.n_records == big_n)]
        if not s.empty and not b.empty:
            rob.append(dict(model=mod, error_type=et, small=s.mean_error.values[0],
                            large=b.mean_error.values[0], big_n=big_n))
rob = pd.DataFrame(rob)
agg = rob.groupby("model").apply(lambda g: pd.Series({
    "mean_err_n80": g.small.mean(), "mean_err_large": g.large.mean()})).reset_index()
x = np.arange(len(agg)); w = 0.35
ax.bar(x - w/2, agg.mean_err_n80, w, label="n=80 (human-verifiable)")
ax.bar(x + w/2, agg.mean_err_large, w, label="largest n (beyond-human)")
ax.set_xticks(x); ax.set_xticklabels(agg.model, rotation=15, ha="right")
ax.set_ylabel("mean error rate (avg over error types)")
ax.set_title("Length robustness by model: mean error at verifiable vs beyond-human length")
ax.legend(); ax.grid(alpha=0.3, axis="y")
fig.tight_layout(); fig.savefig("figures/model_robustness.png", dpi=130); plt.close(fig)

# ---- markdown tables ----
with open("results/tables.md", "w") as f:
    f.write("## Slope classification (error vs log2 length)\n\n")
    t = slopes.copy()
    t["error_type"] = t.error_type.map(PRETTY)
    t = t[["model", "error_type", "slope", "ci_lo", "ci_hi", "p_holm", "class"]]
    t = t.sort_values(["model", "error_type"])
    f.write(t.round(4).to_markdown(index=False)); f.write("\n\n")

    f.write("## Error rate by length (mean) — selected error types\n\n")
    for et in ["sum", "count_returned", "multineedle_omission", "extremum_needle",
               "bounded_recall", "emptyset_fabrication"]:
        f.write(f"\n### {PRETTY[et]}\n\n")
        p = curves[curves.error_type == et].pivot_table(index="model", columns="n_records", values="mean_error")
        f.write(p.round(3).to_markdown()); f.write("\n")

    f.write("\n\n## Extrapolation test (fit n<=80, predict beyond-human band)\n\n")
    big = extra.sort_values("n_records").groupby(["model", "error_type"]).tail(1)
    big["error_type"] = big.error_type.map(PRETTY)
    bt = big[["model", "error_type", "n_records", "predicted", "observed", "within_PI"]]
    bt["excess"] = (big["observed"] - big["predicted"]).round(3)
    f.write(bt.round(3).to_markdown(index=False)); f.write("\n")

print("Wrote figures/classification_heatmap.png, figures/model_robustness.png, results/tables.md")
print("\nLength robustness (mean error over types):")
print(agg.round(3).to_string(index=False))
