"""
Analysis: load raw JSONL results, compute per-error-type rate-vs-length curves with
bootstrap CIs, fit trend slopes (classify growing/stable/shrinking), run the beyond-human
extrapolation/persistence test, and the positional (lost-in-the-middle) analysis.
Produces tables (results/) and figures (figures/).
"""
from __future__ import annotations
import json
import os
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

sys.path.insert(0, os.path.dirname(__file__))
from scorer import ERROR_METRICS, to_error_value

RNG = np.random.default_rng(42)
VERIFIABLE_MAX = 80      # records: human-verifiable band (fit region)
BEYOND_HUMAN_MIN = 640   # records: beyond-human band (test region)

ERROR_LABELS = list(ERROR_METRICS.keys())
PRETTY = {
    "count_total": "Counting (total #)",
    "count_returned": "Filtered counting (#returned)",
    "sum": "Aggregation (sum of quantity)",
    "extremum_needle": "Extremum (global-max needle)",
    "multineedle_omission": "Omission (multi-needle recall)",
    "multineedle_fabrication": "Fabrication (needle precision)",
    "bounded_recall": "Bounded-set recall (regions) [ctrl]",
    "emptyset_fabrication": "Empty-set fabrication [ctrl]",
}


def load(path):
    rows = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def build_long_df(rows):
    """One row per (record, error_type) with the error value in [0,1]-ish."""
    out = []
    for r in rows:
        if r.get("api_error"):
            continue
        m = r["metrics"]
        for label in ERROR_LABELS:
            ev = to_error_value(m, label)
            if ev is None:
                continue
            out.append(dict(model=r["model"], n_records=r["n_records"], seed=r["seed"],
                            input_tokens=r["input_tokens_est"], error_type=label,
                            error=float(ev), parse_ok=m["parse_ok"]))
    return pd.DataFrame(out)


def boot_ci(vals, nboot=2000):
    vals = np.asarray(vals, float)
    if len(vals) == 0:
        return (np.nan, np.nan, np.nan)
    means = [RNG.choice(vals, len(vals), replace=True).mean() for _ in range(nboot)]
    return vals.mean(), np.percentile(means, 2.5), np.percentile(means, 97.5)


def agg_curves(df):
    recs = []
    for (model, et, n), g in df.groupby(["model", "error_type", "n_records"]):
        mean, lo, hi = boot_ci(g["error"].values)
        recs.append(dict(model=model, error_type=et, n_records=n, n=len(g),
                         mean_error=mean, ci_lo=lo, ci_hi=hi))
    return pd.DataFrame(recs).sort_values(["model", "error_type", "n_records"])


def fit_slopes(df):
    """OLS of per-doc error on log2(n_records), per (model, error_type). Holm-corrected."""
    recs = []
    for (model, et), g in df.groupby(["model", "error_type"]):
        x = np.log2(g["n_records"].values.astype(float))
        y = g["error"].values.astype(float)
        if len(np.unique(x)) < 3:
            continue
        res = stats.linregress(x, y)
        recs.append(dict(model=model, error_type=et, slope=res.slope,
                         stderr=res.stderr, pvalue=res.pvalue, rvalue=res.rvalue,
                         intercept=res.intercept, n=len(g)))
    out = pd.DataFrame(recs)
    # Holm correction within each model
    out["p_holm"] = np.nan
    for model, idx in out.groupby("model").groups.items():
        sub = out.loc[idx].sort_values("pvalue")
        m = len(sub)
        adj = []
        prev = 0
        for k, (_, row) in enumerate(sub.iterrows()):
            a = min(1.0, (m - k) * row["pvalue"])
            a = max(a, prev)
            prev = a
            adj.append(a)
        out.loc[sub.index, "p_holm"] = adj
    # classify
    def classify(row):
        ci_lo = row["slope"] - 1.96 * row["stderr"]
        ci_hi = row["slope"] + 1.96 * row["stderr"]
        if row["p_holm"] < 0.05 and ci_lo > 0:
            return "GROWING"
        if row["p_holm"] < 0.05 and ci_hi < 0:
            return "SHRINKING"
        return "STABLE"
    out["ci_lo"] = out["slope"] - 1.96 * out["stderr"]
    out["ci_hi"] = out["slope"] + 1.96 * out["stderr"]
    out["class"] = out.apply(classify, axis=1)
    return out


def extrapolation_test(df):
    """
    Fit error~log2(n) on the verifiable band (n<=VERIFIABLE_MAX), predict the mean error
    in the beyond-human band, and compare to observed. Uses a prediction interval from
    the fit residuals. Reports observed/predicted ratio and whether observed lies within PI.
    """
    recs = []
    for (model, et), g in df.groupby(["model", "error_type"]):
        v = g[g["n_records"] <= VERIFIABLE_MAX]
        b = g[g["n_records"] >= BEYOND_HUMAN_MIN]
        if v["n_records"].nunique() < 2 or len(b) == 0:
            continue
        xv = np.log2(v["n_records"].values.astype(float))
        yv = v["error"].values.astype(float)
        res = stats.linregress(xv, yv)
        # residual std for prediction interval
        resid = yv - (res.intercept + res.slope * xv)
        s = resid.std(ddof=2) if len(resid) > 2 else resid.std()
        for n, gb in b.groupby("n_records"):
            xb = np.log2(float(n))
            pred = res.intercept + res.slope * xb
            obs = gb["error"].mean()
            # 95% prediction band (approx): pred +/- 1.96*s
            pi_lo, pi_hi = pred - 1.96 * s, pred + 1.96 * s
            recs.append(dict(model=model, error_type=et, n_records=int(n),
                             predicted=pred, observed=obs,
                             pi_lo=pi_lo, pi_hi=pi_hi,
                             within_PI=bool(pi_lo <= obs <= pi_hi),
                             ratio=(obs / pred) if abs(pred) > 1e-6 else np.nan,
                             excess=obs - pred))
    return pd.DataFrame(recs)


def positional_analysis(rows, nbins=3):
    """Needle recall by fractional position bin x length, from flag_hits_by_pos."""
    recs = []
    edges = np.linspace(0, 1, nbins + 1)
    binlabel = ["start", "middle", "end"] if nbins == 3 else [f"bin{i}" for i in range(nbins)]
    for r in rows:
        if r.get("api_error"):
            continue
        hits = r["metrics"].get("flag_hits_by_pos") or []
        for pos, hit in hits:
            b = min(nbins - 1, int(pos * nbins))
            recs.append(dict(model=r["model"], n_records=r["n_records"],
                             pos_bin=binlabel[b], hit=int(hit)))
    df = pd.DataFrame(recs)
    if df.empty:
        return df
    return df.groupby(["model", "n_records", "pos_bin"])["hit"].agg(["mean", "count"]).reset_index()


# ---------------- plotting ----------------
def plot_curves(curves, models, outpath):
    ets = ERROR_LABELS
    fig, axes = plt.subplots(2, 4, figsize=(20, 9), sharex=True)
    axes = axes.ravel()
    colors = plt.cm.tab10(np.linspace(0, 1, len(models)))
    for ax, et in zip(axes, ets):
        for c, model in zip(colors, models):
            sub = curves[(curves.error_type == et) & (curves.model == model)]
            if sub.empty:
                continue
            ax.plot(sub.n_records, sub.mean_error, "o-", color=c, label=model, ms=4)
            ax.fill_between(sub.n_records, sub.ci_lo, sub.ci_hi, color=c, alpha=0.15)
        ax.set_xscale("log")
        ax.axvspan(0, VERIFIABLE_MAX, color="green", alpha=0.05)
        ax.axvspan(BEYOND_HUMAN_MIN, 1e5, color="red", alpha=0.05)
        ax.set_title(PRETTY[et], fontsize=10)
        ax.set_xlabel("# records (log)")
        ax.set_ylabel("error rate")
        ax.grid(alpha=0.3)
    axes[0].legend(fontsize=8)
    fig.suptitle("Per-error-type error rate vs document length\n"
                 "(green=human-verifiable band  red=beyond-human band)", fontsize=13)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(outpath, dpi=130)
    plt.close(fig)


def plot_positional(posdf, models, outpath):
    if posdf.empty:
        return
    fig, axes = plt.subplots(1, len(models), figsize=(6 * len(models), 4.5), sharey=True)
    if len(models) == 1:
        axes = [axes]
    order = ["start", "middle", "end"]
    for ax, model in zip(axes, models):
        sub = posdf[posdf.model == model]
        for pb in order:
            s2 = sub[sub.pos_bin == pb].sort_values("n_records")
            if not s2.empty:
                ax.plot(s2.n_records, 1 - s2["mean"], "o-", label=pb, ms=4)
        ax.set_xscale("log")
        ax.set_title(f"{model}\nneedle MISS rate by position")
        ax.set_xlabel("# records (log)")
        ax.set_ylabel("miss rate (1-recall)")
        ax.grid(alpha=0.3)
        ax.legend(title="position in doc")
    fig.tight_layout()
    fig.savefig(outpath, dpi=130)
    plt.close(fig)


def plot_extrapolation(extra, curves, models, outpath):
    """Visualize fit-on-verifiable, extrapolate, observed-vs-predicted for sum & omission."""
    show = ["sum", "multineedle_omission", "count_returned", "extremum_needle"]
    fig, axes = plt.subplots(1, len(show), figsize=(5.2 * len(show), 4.5))
    for ax, et in zip(axes, show):
        for model in models:
            sub = curves[(curves.error_type == et) & (curves.model == model)].sort_values("n_records")
            if sub.empty:
                continue
            ax.plot(sub.n_records, sub.mean_error, "o-", ms=4, label=model)
            ex = extra[(extra.error_type == et) & (extra.model == model)]
            if not ex.empty:
                ex = ex.sort_values("n_records")
                ax.plot(ex.n_records, ex.predicted, "--", color=ax.lines[-1].get_color(), alpha=0.7)
        ax.axvspan(0, VERIFIABLE_MAX, color="green", alpha=0.06)
        ax.axvspan(BEYOND_HUMAN_MIN, 1e5, color="red", alpha=0.06)
        ax.set_xscale("log")
        ax.set_title(PRETTY[et], fontsize=10)
        ax.set_xlabel("# records (log)"); ax.set_ylabel("error rate")
        ax.grid(alpha=0.3); ax.legend(fontsize=7)
    fig.suptitle("Extrapolation test: solid=observed, dashed=predicted from verifiable band (n<=80)", fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(outpath, dpi=130)
    plt.close(fig)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "results/raw/sweep.jsonl"
    rows = load(path)
    print(f"Loaded {len(rows)} raw records from {path}")
    api_err = sum(1 for r in rows if r.get("api_error"))
    parse_err = sum(1 for r in rows if not r.get("api_error") and not r["metrics"]["parse_ok"])
    print(f"  api errors: {api_err}, parse failures: {parse_err}")

    df = build_long_df(rows)
    models = sorted(df.model.unique())
    print(f"  models: {models}")
    print(f"  lengths: {sorted(df.n_records.unique())}")

    curves = agg_curves(df)
    slopes = fit_slopes(df)
    extra = extrapolation_test(df)
    posdf = positional_analysis(rows)

    os.makedirs("results", exist_ok=True)
    os.makedirs("figures", exist_ok=True)
    curves.to_csv("results/curves.csv", index=False)
    slopes.to_csv("results/slopes.csv", index=False)
    extra.to_csv("results/extrapolation.csv", index=False)
    posdf.to_csv("results/positional.csv", index=False)

    # parse-failure rate vs length (format error is itself a length-dependent error)
    pf = (df.assign(parse_fail=1 - df.parse_ok)
            .groupby(["model", "n_records"])["parse_fail"].mean().reset_index())
    pf.to_csv("results/parse_failures.csv", index=False)

    plot_curves(curves, models, "figures/error_vs_length.png")
    plot_positional(posdf, models, "figures/positional.png")
    plot_extrapolation(extra, curves, models, "figures/extrapolation.png")

    # ---- console summary ----
    print("\n=== SLOPE CLASSIFICATION (error vs log2 length) ===")
    print(slopes[["model", "error_type", "slope", "ci_lo", "ci_hi", "p_holm", "class"]]
          .to_string(index=False))
    print("\n=== EXTRAPOLATION (beyond-human band, observed vs predicted) ===")
    if not extra.empty:
        big = extra[extra.n_records == extra.n_records.max()]
        print(big[["model", "error_type", "n_records", "predicted", "observed", "ratio", "within_PI"]]
              .to_string(index=False))
    print("\nSaved: results/*.csv, figures/*.png")


if __name__ == "__main__":
    main()
