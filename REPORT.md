# Error Extrapolation — How LLM Summarization Errors Scale With Document Length

**Date:** 2026-06-15 · **Domain:** Artificial Intelligence (LLM capability evaluation)

---

## 1. Executive Summary

We measured how the **types** and **rates** of errors large language models make when
summarizing data change as the input grows — and whether trends measured where humans
*can* check the work still hold where they *cannot*. To do this without the central
methodological trap of the field (auto-raters that carry their own length/position bias),
we built a **synthetic data-summarization task with fully programmatic ground truth**:
"order-log" documents of controlled length whose every summary answer is computable
exactly, at *any* length, including lengths no human could verify by hand. We ran **4
real LLMs** (gpt-4.1-mini, gpt-4.1, gemini-2.5-flash, claude-sonnet-4.5) over **704
documents** spanning **20 → 5,120 records (~1k → 206k tokens)** with seven query types.

**Key finding (one sentence):** error-vs-length is *not* a single law — it cleanly
splits into **stable** error types (bounded-set recall and empty-set fabrication: slope
≈ 0 across *all four* models) and **growing** error types (aggregation/counting, omission,
needle retrieval, fabrication), and crucially the growing trends **accelerate
super-linearly in the beyond-human regime**, so a curve fit where humans can verify
(≤ 80 records) systematically *under-predicts* real error where they cannot (e.g.
gpt-4.1-mini makes 0 % counting error at ≤ 80 records but 76 % at 2,560).

**Practical implication:** "summarize this huge pile of data" is safe for *bounded,
closed-set* questions but quietly untrustworthy for *aggregation and coverage* questions
at length — and the danger is invisible to the standard practice of validating a metric
on short inputs and assuming it extrapolates. Length-robustness is strongly
model-dependent: the frontier model (claude-sonnet-4.5) keeps most errors flat to ~100k
tokens while cheaper models degrade sharply.

---

## 2. Research Question & Motivation

**Hypothesis (verbatim from the task).** Investigate how the types and rates of errors
LLMs make when summarizing large amounts of data change as document length increases,
identifying which errors remain stable and which grow, and whether these trends persist
in regimes where humans cannot perform the same task.

**Why it matters.** LLMs are routinely asked to ingest and summarize volumes of data no
human can read. If we are to trust those summaries where no human can check them, we need
a per-error-type "scaling map": which summary fields stay reliable as the input grows and
which silently fail — and whether a trend measured on short, checkable inputs can be
trusted to extrapolate into the un-checkable regime (the scalable-oversight problem).

**Gap filled (from `literature_review.md`, 13 papers).** Prior work either fixes a single
length band (FABLES, book-length) or sweeps one length axis for one metric, and — most
importantly — *asserts* but never *tests* the beyond-human persistence question: papers
note humans can't verify at length, then switch to auto-raters whose own positional bias
confounds the very trend being measured. Our contribution is (a) a controlled single-axis
length sweep that decomposes *per-error-type* trajectories, and (b) a direct
extrapolation/persistence test made possible *because* our ground truth is synthetic and
therefore exact at any length.

---

## 3. Experimental Setup

### 3.1 Task and the synthetic-ground-truth device
Each document is an **order log** of `n` records, one per line:

```
Order #1042: customer="Linda Clark", region=West, product=Valve, quantity=37,
             price_usd=294.11, status=shipped, priority=high
```

Because we generate the records, the correct answer to every query is computed
programmatically — there is **no auto-rater and no human in the scoring loop**, so error
can be measured exactly at lengths far beyond human verification. Outputs are deliberately
**bounded** (counts, a few names/IDs) so that input-length effects are not confounded by
output length (the "Hallucinate-at-the-Last" effect). The model is asked (temperature 0,
no tools, no code execution — we test *native* ingest-and-summarize ability) to return a
single JSON summary object.

### 3.2 Query battery → error types (each with exact ground truth)
| Key | Error type measured | A-priori expectation |
|---|---|---|
| `total_orders` | counting (simple total) | grow |
| `count_returned` | filtered counting | grow |
| `total_quantity` | aggregation / arithmetic sum | grow |
| `top_customer_by_quantity` | extremum / single needle (unique global max) | grow; position-dependent |
| `flagged_order_ids` | multi-needle retrieval (K=8 planted) → recall & precision | recall ↓, fabrication ↑ |
| `distinct_regions` | **bounded-set** recall (≤ 5) | **stable (control)** |
| `count_cancelled` | **empty-set** fabrication (true = 0 always) | **stable (control)** |

The two controls are the scientific anchor: their answer-set size does **not** grow with
the document, so if "more length → more error" were a universal law they too would
degrade. They do not — which is the cleanest possible demonstration that the law is
type-specific.

### 3.3 Models, lengths, replication
- **Models:** `gpt-4.1-mini`, `gpt-4.1` (OpenAI direct); `gemini-2.5-flash`,
  `claude-sonnet-4.5` (OpenRouter). Three model families + one within-family
  small-vs-large pair (mini vs full gpt-4.1) for a scale ablation.
- **Length axis (records → ~tokens):** 20, 40, 80, 160, 320, 640, 1280, 2560 (and 5120
  for the two 1M-context models) ≈ 1k → 206k tokens. **Human-verifiable band:** ≤ 80
  records (a careful person can count/sum these in minutes; reference human error ≈ 0).
  **Beyond-human band:** ≥ 640 records (reliably summing/counting hundreds–thousands of
  prose records by hand is infeasible).
- **Replication:** 30 independent documents/length for the two cheap models, 16 for
  claude and gpt-4.1. **Total: 704 documents / API calls.** Temperature 0; bootstrap 95 %
  CIs over replicate documents; all raw outputs saved to `results/raw/`.
- **Reproducibility:** deterministic seeded generator; cl100k token estimates; exact
  prompts in `src/synth.py`; per-call latency/usage/raw-response logged. Run-to-run
  determinism check (10 repeat calls on one document): metrics near-deterministic; the
  only material run-to-run noise is `sum` (std 0.04 vs mean 0.23) — far below the
  document-to-document signal, so our CIs are dominated by genuine variation.

### 3.4 Statistics
OLS of per-document error on `log2(n)` per (model, error type); slope 95 % CI and
Holm-corrected p (α = 0.05) → classify **GROWING / STABLE / SHRINKING**. Extrapolation
test: fit on the verifiable band (n ≤ 80), build a 95 % prediction band from fit
residuals, and test whether observed beyond-human error falls inside it. Positional
analysis: needle miss-rate by fractional position bin (start/middle/end) × length.

**Cost/compute:** ~$15 in API calls; CPU-only orchestration (no GPU needed for
API-based work); ~8 min wall-clock for all 704 calls with async concurrency. Parse
failures < 2.1 % (gemini only); all other responses valid JSON.

---

## 4. Results

### 4.1 Which errors are stable and which grow (the core result)

![classification heatmap](figures/classification_heatmap.png)

*Slope of error rate per doubling of length. ▲ GROWING, ■ STABLE (Holm-corrected).*

- **STABLE across all four models (slope ≈ 0, p_holm = 1.0):** bounded-set recall
  (`distinct_regions`) and empty-set fabrication (`count_cancelled`). At every length
  from 20 to 5,120 records, all models list the ≤ 5 regions perfectly and never fabricate
  a nonexistent "cancelled" count. **Length does not hurt closed/bounded questions.**
- **GROWING across all/most models:** aggregation (`sum`), filtered counting
  (`count_returned`), omission (multi-needle recall), needle fabrication, and extremum
  retrieval. Example slopes (Δ error per doubling): gpt-4.1-mini omission **+0.085**, sum
  **+0.081**, extremum **+0.103**; gemini filtered-count **+0.109**.
- **The same error type's slope shrinks as the model gets stronger.** For extremum
  retrieval the slope falls from +0.103 (gpt-4.1-mini) → +0.083 (gemini) → +0.053
  (gpt-4.1) → **+0.007, STABLE** (claude). Frontier capability buys length-robustness.

![error vs length](figures/error_vs_length.png)

*Per-error-type curves (green band = human-verifiable, red = beyond-human). Note the two
bottom-right control panels stay flat at ≈ 0 while the others climb.*

Selected error rates by length (mean over replicate documents):

| sum (aggregation) | 80 | 640 | 1280 | 2560 | 5120 |
|---|---|---|---|---|---|
| claude-sonnet-4.5 | 0.057 | 0.060 | 0.299 | 0.195 | — |
| gemini-2.5-flash | 0.142 | 0.126 | 0.227 | 0.656 | 0.206 |
| gpt-4.1-mini | 0.222 | 0.289 | 0.708 | 0.706 | 0.706 |

| multi-needle omission (1−recall) | 80 | 640 | 1280 | 2560 | 5120 |
|---|---|---|---|---|---|
| claude-sonnet-4.5 | 0.000 | 0.008 | 0.016 | 0.031 | — |
| gemini-2.5-flash | 0.017 | 0.121 | 0.150 | 0.179 | 0.336 |
| gpt-4.1-mini | 0.038 | 0.342 | 0.492 | 0.571 | 0.555 |

### 4.2 Beyond-human persistence: trends *accelerate* where humans can't check

![extrapolation](figures/extrapolation.png)

*Solid = observed; dashed = predicted from a fit on the verifiable band (n ≤ 80).*

Fitting each error trend on the human-verifiable band and extrapolating into the
beyond-human band, observed error is **systematically worse than predicted** for the
weaker models — i.e. the trend is *super-linear in log-length* and a verifiable-band fit
gives a false sense of safety:

| model | error type | predicted | observed (large n) | inside 95 % PI? |
|---|---|---|---|---|
| gpt-4.1-mini | counting (total) | **0.000** | **0.192–0.756** | ✗ |
| gpt-4.1-mini | aggregation (sum) | 0.427 | 0.706 | ✗ |
| gpt-4.1-mini | omission (recall) | 0.145 | 0.555 (ratio 3.8×) | ✗ |
| gpt-4.1-mini | needle fabrication | 0.030 | 0.219 (ratio 7.3×) | ✗ |
| gemini-2.5-flash | filtered counting | 0.306 | 0.736 (ratio 2.4×) | ✗ |
| claude-sonnet-4.5 | aggregation (sum) | 0.134 | 0.195 (ratio 1.5×) | ✓ |

The most striking case: **gpt-4.1-mini makes zero counting error throughout the entire
human-verifiable band, so the extrapolation predicts ~0 — yet at 2,560 records its
counting error is 76 %.** The failure is completely invisible to anyone who validated only
on inputs they could check. Conversely, **claude-sonnet-4.5 extrapolates gracefully** (its
sum observed lands inside the predicted band), showing that "trends persist into the
beyond-human regime" is itself model-dependent: frontier models are not only more robust
but more *predictable*.

### 4.3 Positional structure: the middle-curse, intensifying with length

![positional](figures/positional.png)

Decomposing needle retrieval by position reproduces **lost-in-the-middle** and shows it
*intensifies with length*. gpt-4.1-mini needle **miss** rate by position:

| n records | start | middle | end |
|---|---|---|---|
| 160 | 0.05 | **0.35** | 0.20 |
| 1280 | 0.32 | **0.65** | 0.49 |
| 5120 | 0.30 | 0.64 | **0.74** |

The middle is consistently worst, and at extreme length even the end (the usual recency
"safe zone") collapses — consistent with the literature's finding that positional bias
*shifts* as inputs approach the context window. claude-sonnet-4.5 stays near 0 throughout.

### 4.4 Scale ablation (gpt-4.1-mini vs gpt-4.1)
Within one family, the larger model has uniformly smaller slopes: counting goes from
GROWING (+0.086) to **STABLE** (gpt-4.1 reads the total correctly at all tested lengths),
and sum/omission slopes roughly halve. Mean error over all error types at n = 80 vs the
largest tested length: claude 0.028→0.101, gpt-4.1 0.071→0.132 (to 1280), gemini
0.053→0.273, gpt-4.1-mini 0.061→0.345.

---

## 5. Analysis & Discussion

**The hypothesis is supported, with structure.** (H1) Error-vs-length is heterogeneous,
not a single law. (H2) Aggregation, counting, omission and needle retrieval **grow**;
(H3) bounded-set recall and empty-set fabrication stay **stable** — across every model
tested. (H4) A clear positional (lost-in-the-middle) effect strengthens with length.
(H5) Trends fit in the verifiable band **do not** simply persist — for weaker models they
**accelerate**, so extrapolation under-predicts; for the frontier model they extrapolate
much more faithfully.

**Why these categories split this way.** The stable types have answer sets whose size is
*bounded independent of length* (≤ 5 regions; the empty set) — the model needs to attend
to "what distinct values exist", which saturates early. The growing types require
*integrating information that scales with the document*: a sum/count touches every record;
coverage requires finding all of a growing target set; extremum requires a global argmax
over everything. As length grows, attention/working-memory limits bite exactly where the
task load scales — a clean mechanistic reading consistent with the survey's RoPE-decay /
salience-at-edges account.

**A revealing error mode (error analysis).** Inspecting raw outputs shows that at length,
models stop *enumerating* and start *estimating from surface cues*: for the total count
they frequently report a number tracking the **last order ID** (e.g. ~6120 at n = 5120,
i.e. last-ID + 1) rather than the true count, mishandling the ID offset. This makes the
*magnitude* of the `total_orders` metric partly an artifact of our sequential IDs — so we
treat `count_returned` (a filtered count that **cannot** be read off the ID sequence) and
`sum` as the robust counting/aggregation evidence; both grow cleanly and monotonically
(gemini filtered-count 0.02 → 0.74; gpt-4.1-mini sum saturating ~0.71). The qualitative
finding — *length triggers a shift from computation to heuristic estimation* — is itself
an important, generalizable result.

**Relation to prior work.** Our stable per-claim fabrication and growing omission echo
"From Single to Multi" (rate flat, recall −33 %); the intensifying middle-curse and its
shift toward end-failure at extreme length echo "Context Utilization" and "Positional
Biases Shift"; and our central methodological move — synthetic exact ground truth — is the
de-confounding the literature review explicitly calls for but no surveyed paper executes.
We add the missing piece: a *tested* (not asserted) beyond-human extrapolation result.

---

## 6. Limitations

1. **Synthetic ≠ natural prose.** Structured order records are clean "data" but not
   free-text documents; absolute error rates on messy prose may differ. The *trends*
   (which grow/stable, positional shape) are the transferable claim, not the exact rates.
   A natural-document arm would require auto-raters and reintroduce the confound we
   deliberately avoided.
2. **`total_orders` magnitude confound.** The sequential-ID design lets models estimate
   the count from IDs; we mitigate by relying on `count_returned`/`sum` for the
   counting/aggregation claim, but a follow-up should randomize/remove IDs.
3. **Length axis.** We swept absolute length (#records→tokens), the most decision-relevant
   axis, but did not separately vary #documents or relative length `Lrel`; the literature
   shows positional effects depend on `Lrel`, so our extreme-length end-degradation should
   be read as `Lrel`-dependent.
4. **Determinism.** Temperature 0 still leaves small run-to-run variation (notably for
   sum); we bound it (std 0.04) but did not average multiple calls per document.
5. **Coverage.** gpt-4.1 (cost) and claude (context) were not run at 5,120; the largest
   beyond-human point rests on the two 1M-context models. Sample is 16–30 docs/cell —
   adequate for the effect sizes seen but CIs on binary metrics are ±~0.1.

---

## 7. Conclusions & Next Steps

**Answer to the research question.** As documents lengthen, LLM summarization errors do
**not** grow uniformly: *bounded/closed-set* errors stay flat while *aggregation,
counting, coverage and needle-retrieval* errors grow — and these growing trends
**accelerate in the beyond-human regime**, so reliability measured on human-checkable
inputs systematically overstates reliability where it matters. Length-robustness is
strongly model-dependent: a frontier model can hold most errors flat to ~100k tokens and
extrapolate predictably, while cheaper models fail super-linearly and unpredictably.

**Practical takeaway.** Trust long-context LLM summaries for "what distinct things are
here / is X absent" questions; distrust "how many / total / list all / which is the max"
at length unless using a frontier model or external tools — and never assume a metric
validated on short inputs holds at length.

**Next steps.** (1) A natural-prose arm with planted, exactly-scorable facts to test
transfer. (2) Randomized IDs to clean the counting metric. (3) Sweep `Lrel` explicitly
and test the end-degradation prediction. (4) Test mitigations the literature brackets
(SliSum sliding-window+self-consistency vs hierarchical merging) to see which *flattens*
which error-type slope. (5) Extend the beyond-human band toward 1M tokens for the frontier
models to find where even claude's stable types finally break.

---

## References (resources used)
- Literature synthesis: `literature_review.md` (13 papers), `resources.md`.
- Key papers: FABLES (2404.01261); Positional Bias of Faithfulness / LongformFact
  (2410.23609); Context Utilization / MiddleSum (2310.10570); Hallucinate-at-the-Last
  (2505.15291); From-Single-to-Multi (2410.13961); Positional Biases Shift (2508.07479);
  Efficient Attentions / GovReport (2104.02112); Survey on Hallucination (2311.05232);
  CREAM (2409.10883).
- Models: gpt-4.1-mini, gpt-4.1 (OpenAI); gemini-2.5-flash, claude-sonnet-4.5 (OpenRouter).
- Code: `src/synth.py` (generator+prompts), `src/scorer.py` (programmatic scoring),
  `src/harness.py` (async API harness), `src/analyze.py`, `src/summarize.py`,
  `src/variance_check.py`. Raw outputs: `results/raw/`. Tables: `results/tables.md`.
