# Error Extrapolation

How do the **types** and **rates** of errors LLMs make when summarizing data change as
the document grows — which stay stable, which grow, and do trends measured where humans
*can* verify still hold where they *cannot*? We answer this with a **synthetic
data-summarization task with fully programmatic ground truth** (no auto-rater confound),
running 4 real LLMs over 704 documents from 20 → 5,120 records (~1k → 206k tokens).

## Key findings
- **Error-vs-length is not one law — it splits cleanly by type.** Bounded-set recall and
  empty-set fabrication are **STABLE** (slope ≈ 0) across *all 4 models*; aggregation,
  counting, omission, needle-retrieval and fabrication **GROW** with length.
- **Trends accelerate in the beyond-human regime.** A curve fit on the human-verifiable
  band (≤ 80 records) **under-predicts** real error at length: gpt-4.1-mini makes **0 %**
  counting error at ≤ 80 records but **76 %** at 2,560.
- **Lost-in-the-middle, intensifying with length.** Needle miss-rate is highest in the
  document middle and the gap widens with length; at extreme length even the end fails.
- **Length-robustness is model-dependent.** claude-sonnet-4.5 keeps most errors flat to
  ~100k tokens and extrapolates predictably; cheaper models (gpt-4.1-mini, gemini-2.5-flash)
  degrade super-linearly. Within a family, the larger model (gpt-4.1 > gpt-4.1-mini) is flatter.
- **Error mode:** at length, models stop *counting* and start *estimating from surface
  cues* (e.g. reading the count off the order-ID sequence).

See **[REPORT.md](REPORT.md)** for full methodology, statistics, and discussion.

## Reproduce
```bash
uv venv && source .venv/bin/activate
uv add openai tiktoken numpy pandas matplotlib scipy statsmodels seaborn tenacity tabulate
export OPENAI_API_KEY=...   # OpenAI direct
export OPENROUTER_KEY=...   # OpenRouter (gemini, claude)

# Collect data (async, checkpointed/resumable to results/raw/sweep.jsonl)
cd src && python harness.py --models gpt-4.1-mini gemini-2.5-flash \
    --lengths 20 40 80 160 320 640 1280 2560 --reps 30 --out ../results/raw/sweep.jsonl
cd ..
# (additional arms: claude-sonnet-4.5, gpt-4.1 ablation, n=5120 extension — see REPORT.md §3.3)

# Analyze + figures + tables
cat results/raw/sweep*.jsonl > results/raw/combined.jsonl
python src/analyze.py results/raw/combined.jsonl
python src/summarize.py
```

## File structure
```
planning.md              # Phase 0/1: motivation, novelty, full experimental plan
REPORT.md                # primary deliverable: methods, results, analysis
src/
  synth.py               # seeded synthetic order-log generator + summary prompt
  scorer.py              # programmatic scoring of model JSON vs exact ground truth
  harness.py             # async multi-model API harness (retry + JSONL checkpoint/resume)
  analyze.py             # curves, bootstrap CIs, slope classification, extrapolation, positional
  summarize.py           # classification heatmap, robustness figure, markdown tables
  variance_check.py      # temperature-0 run-to-run determinism check
results/
  raw/                   # raw model outputs + ground truth + metrics (JSONL)
  curves.csv slopes.csv extrapolation.csv positional.csv tables.md  # aggregated results
figures/
  error_vs_length.png classification_heatmap.png extrapolation.png positional.png model_robustness.png
literature_review.md resources.md   # pre-gathered background (13 papers)
```
