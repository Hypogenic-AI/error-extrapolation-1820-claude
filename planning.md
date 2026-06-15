# Planning — Error Extrapolation

## Motivation & Novelty Assessment

### Why This Research Matters
LLMs are increasingly deployed to ingest and summarize volumes of data far beyond
what any human can read — logs, transaction tables, document dumps, sensor records.
If we are to trust these summaries in regimes where no human can check them, we need
to know *which kinds of errors stay bounded as the input grows and which silently
explode*. The practical payoff is an early-warning map: a per-error-type "scaling law"
that tells an operator which summary fields remain reliable at 100k tokens and which
become untrustworthy — and whether a trend measured on short, checkable inputs can be
trusted to extrapolate into the un-checkable regime (scalable oversight).

### Gap in Existing Work
The literature review (13 papers) shows: (1) **no paper systematically sweeps a single
length axis while decomposing error *type* trajectories** — each work fixes a length
band (FABLES) or sweeps one axis for one metric. (2) The **beyond-human persistence
question is asserted but never tested**: papers note humans can't verify at length, then
*switch* to auto-raters, without checking whether the error-vs-length trend extrapolated
from the verifiable regime still holds. (3) The **auto-rater length-confound** (a rater
with its own positional bias measuring positional error) is acknowledged but rarely
controlled — measuring error-vs-length with a biased rater is circular.

### Our Novel Contribution
We sidestep the rater confound entirely by constructing a **synthetic data-summarization
task with fully programmatic ground truth**. We generate "order-log" documents from
controlled records, so the correct answer to every summary query is computable exactly,
at *any* length, including lengths no human could verify by hand. This yields:
1. **Per-error-type rate-vs-length curves** on one controlled axis (#records → tokens),
   classifying each error type as *growing*, *stable*, or *shrinking*.
2. A direct **extrapolation test**: fit error-vs-length in the human-verifiable band
   (≤80 records), extrapolate, and test whether the trend persists in the beyond-human
   band (≥640 records) — measurable here *because* ground truth is synthetic.
3. **De-confounded positional analysis** (lost-in-the-middle) via planted needles at
   recorded positions, with bounded output (no output-length confound).

### Experiment Justification
- **E1 — Length sweep, multi-error-type (core):** 8 log-spaced lengths × multiple
  models × many replicate documents; measures every error type's rate vs length. Needed
  to answer the central "which grow / which stay stable" question.
- **E2 — Beyond-human extrapolation test:** fit trends on the verifiable band, test
  persistence in the beyond-human band. Needed to answer the hypothesis's signature
  clause ("regimes where humans cannot perform the task").
- **E3 — Positional (lost-in-the-middle) analysis:** needle recall by document position
  vs length. Needed to connect our results to the dominant length phenomenon in the
  literature and to show *where* in the input errors arise.
- **E4 — Model-family & scale ablation:** repeat the sweep across 3 model families plus
  a within-family small-vs-large pair. Needed for external validity (do trends generalize
  across providers?) and to test the literature claim that self-consistent errors grow
  with model scale.

---

## Research Question
As the length of a data document grows, how do the **types** and **rates** of errors an
LLM makes when summarizing it change — which error types stay stable and which grow — and
do trends fit in the human-verifiable band still hold in the beyond-human band?

## Hypothesis Decomposition
- **H1 (heterogeneous scaling):** error rate vs length is *not* a single law; different
  error types have different (even opposite) slopes vs log(length).
- **H2 (which grow):** aggregation/counting (sum, filtered counts) and coverage/omission
  (multi-needle recall) errors *grow* with length.
- **H3 (which stay stable):** bounded-set tasks (distinct regions) and fabrication on
  empty sets stay roughly *stable*.
- **H4 (positional):** needle retrieval shows a position effect (lost-in-the-middle or
  end-recency) that interacts with length.
- **H5 (extrapolation/persistence):** trends fit in the verifiable band (≤80 records)
  extrapolate to the beyond-human band (≥640 records) for some error types but may
  break (accelerate) for others.

Independent variable: document length (number of records, log-spaced 20→2560; also
reported in tokens and as relative length Lrel = input/context-window).
Dependent variables: per-error-type rates (count exact-match & relative error, sum
relative error, needle recall & precision, extremum accuracy, bounded-set recall,
empty-set fabrication rate), and needle recall by position bin.

## Proposed Methodology

### Approach
Synthetic "order log" documents. Each record:
`Order #<id>: customer="<Name>", region=<R>, product=<P>, quantity=<q>, price_usd=<p>, status=<s>, priority=<pr>`
Ground truth for every query is computed programmatically from the generated records.
The model is asked (temperature 0) to read the log and emit a strict-JSON summary report.
**No tools / no code execution** — we test the model's native ingest-and-summarize ability
(the capability the hypothesis is about). Outputs are deliberately *bounded* (counts, a
few names/ids) so input-length effects are not confounded by output length
(Hallucinate-at-the-Last).

### Query battery (error types, each with exact ground truth)
| Key | Error type | Expected |
|---|---|---|
| `total_orders` | counting (simple total) | grow |
| `count_returned` | filtered counting | grow |
| `total_quantity` | aggregation / arithmetic sum | grow |
| `top_customer_by_quantity` | extremum / single-needle (unique max) | grow; position-dep |
| `flagged_order_ids` | multi-needle retrieval (K=8 planted), recall & precision | recall↓ (omission grow), positional |
| `distinct_regions` | bounded-set recall (≤5) | stable (control) |
| `count_cancelled` | empty-set fabrication (true=0) | stable/low (control) |

### Experimental Steps
1. Build deterministic synthetic generator (seeded) + programmatic scorer.
2. Validate harness on tiny scale (n=20) with one model; confirm JSON parsing & scoring.
3. Run E1 full sweep: lengths {20,40,80,160,320,640,1280,2560} × {gpt-4.1-mini,
   gemini-2.5-flash, claude-sonnet-4.5} × R replicate docs (R=24 for mini/flash, R=16
   for sonnet to manage cost). Checkpoint every result to JSONL (resumable).
4. Run E4 scale ablation: gpt-4.1 (full model) on a length subset.
5. Score all outputs; aggregate with bootstrap 95% CIs.
6. E2: fit error~log(n) on verifiable band, extrapolate, test persistence.
7. E3: positional needle-recall analysis.
8. Visualize, run statistics, write report.

### Baselines
- **Human-error reference:** ~0 in the verifiable band (≤80 records a careful human can
  count/sum); infeasible beyond — this *defines* the beyond-human regime, not a numeric
  baseline.
- **Trivial baselines per query** (sanity): e.g. constant-guess, last-value — to confirm
  the task is non-trivial and models are doing better than chance where they succeed.
- **Cross-model comparison:** each model is a baseline for the others (same test docs).
- **Extrapolation baseline:** the verifiable-band linear fit is the predictor whose
  persistence we test against observed beyond-human error.

### Evaluation Metrics
- Counting/sum: exact-match rate and **signed/abs relative error** |pred−true|/true.
- Needle multi-set: **recall**, **precision**, **fabrication rate** (1−precision).
- Extremum: exact-match accuracy of the max record's customer.
- Bounded recall: recall over distinct regions.
- Empty-set: **fabrication rate** (P[pred≠0]).
- Positional: recall vs fractional needle position (3 bins: start/middle/end).
All with bootstrap 95% CIs over replicate documents.

### Statistical Analysis Plan
- Trend test: OLS regression of per-doc error metric on log2(#records); report slope,
  95% CI, p-value. Classify: slope CI>0 → *growing*; CI spans 0 → *stable*; CI<0 →
  *shrinking*. Significance α=0.05, Holm correction across error types.
- Beyond-human persistence: fit on verifiable band (n≤80), build prediction interval,
  test whether observed mean error at n≥640 lies inside it (persist) or above
  (accelerate). Report ratio observed/predicted.
- Positional: logistic regression of needle-hit on position-bin × log(n).
- Variance: re-run a cell with multiple model seeds / repeated calls to bound run-to-run noise.

## Expected Outcomes
H1–H4 supported would show heterogeneous slopes: sum/counting/recall growing, regions/
empty-set flat, a positional dip. H5: some trends extrapolate cleanly (linear in log n),
others accelerate (super-linear) in the beyond-human band — the key practical warning.
Refutation would be a single uniform error law or no length dependence at all.

## Timeline and Milestones
- Generator + scorer + harness: 30 min. Tiny validation: 10 min. Full data collection
  (async, checkpointed): 60–90 min. Analysis + figures: 40 min. Report: 30 min.
- 25% buffer for API flakiness / JSON-parse fixes (robust retry + repair built in).

## Potential Challenges
- **JSON parse failures** → strict response_format / json mode + a repair fallback; count
  parse failures as a separate "format error" metric (itself a length-dependent error!).
- **Context limits / cost** at 2560 records → cap ~80k tokens (well within 200k–1M
  windows); cheap models for the dense sweep, flagship only on a subset.
- **Model nondeterminism at temp 0** → multiple replicate docs + a seed-variance check.
- **Name-matching ambiguity** in recall scoring → normalize strings; use order IDs for
  the multi-needle set (exact integer match).
- **API rate limits** → async semaphore + exponential backoff + JSONL checkpointing/resume.

## Success Criteria
- Clean per-error-type rate-vs-length curves with CIs for ≥3 models.
- A defensible *classification* of each error type as growing/stable/shrinking with stats.
- A quantitative extrapolation/persistence result for the beyond-human band.
- All ground truth programmatic (no auto-rater confound); fully reproducible (seeds,
  versions, prompts, raw outputs saved).
