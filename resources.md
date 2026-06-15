# Resources Catalog — Error Extrapolation

## Summary
Resources gathered to investigate how the **types** and **rates** of errors LLMs make when
summarizing large documents change as **document length** increases — which errors stay stable,
which grow, and whether the trends persist in **regimes where humans cannot verify** the task.

- **Papers downloaded:** 13 PDFs (12 distinct works, all deep-read) → `papers/`
- **Datasets:** 3 length-sweep corpora sampled + 4 annotated faithfulness benchmarks → `datasets/`, `code/`
- **Code repositories cloned:** 4 → `code/`

See `literature_review.md` for the full synthesis and `papers/README.md`, `datasets/README.md`,
`code/README.md` for details.

---

## Papers (13 PDFs)
| Title | Year | arXiv | File | Key info |
|-------|------|-------|------|----------|
| FABLES: Book-Length Faithfulness | 2024 | 2404.01261 | `papers/2404.01261_*.pdf` | Human error taxonomy; auto-raters fail at length |
| On Positional Bias of Faithfulness (Long-form) | 2024 | 2410.23609 | `papers/2410.23609_*.pdf` | U-shaped faithfulness; LongformFact benchmark |
| On Context Utilization in Summarization | 2023 | 2310.10570 | `papers/2310.10570_*.pdf` | Middle-curse; MiddleSum; evaluator bias |
| Hallucinate at the Last | 2025 | 2505.15291 | `papers/2505.15291_*.pdf` | Errors grow at output end (output-length axis) |
| From Single to Multi (MDS) | 2024 | 2410.13961 | `papers/2410.13961_*.pdf` | N=2→10; rate flat, recall −33%, abstention collapses |
| SliSum (sliding + self-consistency) | 2024 | 2407.21443 | `papers/2407.21443_*.pdf` | Mitigation gain grows with length |
| Context-Aware Hierarchical Merging | 2025 | 2502.00977 | `papers/2502.00977_*.pdf` | Merging compounds errors >100k tok |
| Positional Biases Shift (context-window limits) | 2025 | 2508.07479 | `papers/2508.07479_*.pdf` | Relative-length `Lrel`; LiM vanishes at Lrel→1 |
| Too Consistent to Detect | 2025 | 2505.17656 | `papers/2505.17656_*.pdf` | Self-consistent errors stable/grow; defeat detectors |
| Efficient Attentions / GovReport | 2021 | 2104.02112 | `papers/2104.02112_*.pdf` | More input → less hallucination; GovReport dataset |
| Survey on Hallucination in LLMs | 2023 | 2311.05232 | `papers/2311.05232_*.pdf` | Canonical taxonomy; RoPE middle-curse cause |
| CREAM (meeting summ eval) | 2024 | 2409.10883 | `papers/2409.10883_*.pdf` | Scalable oversight; completeness corr collapses |

## Datasets
| Name | Source | Size | Task | Location | Notes |
|------|--------|------|------|----------|-------|
| GovReport | HF `ccdv/govreport-summarization` | ~19k docs | Long-doc summ | `datasets/govreport/` (samples) | doc median ~6k words |
| arXiv | HF `ccdv/arxiv-summarization` | large | Sci paper summ | `datasets/arxiv/` (samples) | widest length range |
| PubMed | HF `ccdv/pubmed-summarization` | large | Biomedical summ | `datasets/pubmed/` (samples) | shorter band |
| LongformFact | github meetdavidwan | 8 datasets | Faithfulness GT | `code/longformfact/data/` | human labels + rankings |
| FABLES | github mungg | 3,158 claims | Book-length faithfulness GT | `code/FABLES/data/FABLES.json` | annotations only |
| Hallucination_MDS | github megagonlabs | SummHay N=2..10 | Multi-doc hallucination | `code/Hallucination_MDS/data/` | #docs axis |
| MiddleSum | github ntunlp | 225 | Middle-salient stress | `code/MiddleSum/.../middlesum.jsonl` | LiM test |

## Code Repositories
| Name | URL | Purpose | Location |
|------|-----|---------|----------|
| longformfact | github.com/meetdavidwan/longformfact | Faithfulness metric meta-eval + positional analysis | `code/longformfact/` |
| FABLES | github.com/mungg/FABLES | Book-length human annotations + parsing | `code/FABLES/` |
| MiddleSum | github.com/ntunlp/MiddleSum | Middle-curse benchmark + eval | `code/MiddleSum/` |
| Hallucination_MDS | github.com/megagonlabs/Hallucination_MDS | Multi-doc N-sweep benchmark + LLM-judge | `code/Hallucination_MDS/` |

---

## Resource-Gathering Notes

### Search strategy
Paper-finder service (`find_papers.py`) with three queries (faithfulness/length, scalable
oversight, error-rate vs context length) + targeted web search + arXiv-API title resolution.
Deep reading of all 12 core PDFs was parallelized via a 12-agent extraction workflow that
returned structured findings (error taxonomy, length-dependence, datasets, metrics, code links).

### Selection criteria
Prioritized papers that (a) define error *taxonomies*, (b) report *length/position* trends,
(c) work in *long/book-length* regimes, or (d) address *auto-rater vs human* reliability —
the three pillars of the hypothesis. Conservative paper-finder relevance scores were
supplemented by topical judgment (most length-relevant papers scored 1 but are central).

### Challenges
- Paper-finder `--mode diligent` timed out (>300s); `--mode fast` succeeded.
- Semantic Scholar graph API rate-limited (HTTP 429); switched to arXiv API for ID resolution.
- No `unzip` binary; used Python `zipfile` for FABLES.
- FABLES ships annotations only (book text is copyrighted) — fine for error-taxonomy study.

### Gaps / workarounds
- No existing dataset provides a single controlled length-axis sweep with per-error-type
  labels → the experiment should *construct* length bins (truncation / concatenation /
  synthetic needle insertion) from GovReport/arXiv/PubMed and label errors with validated
  auto-raters.

---

## Recommendations for Experiment Design
1. **Primary datasets:** GovReport + arXiv + PubMed for a controlled *absolute-length* sweep;
   Hallucination_MDS for the *#documents* axis; LongformFact + FABLES as human-validated
   faithfulness ground truth for calibrating raters before extrapolation.
2. **Baselines / methods:** single-pass long-context summarization vs. SliSum vs. hierarchical
   merging — known to have opposite length behaviors.
3. **Metrics:** MiniCheck / AlignScore / SummaC over atomic facts (faithfulness rate);
   per-bin faithfulness + **sensitivity** (positional decomposition); FACT-REC / A3CU
   (omission/coverage); abstention rate (fabrication). Report each error *type* vs length.
4. **Most useful code:** `longformfact` (metrics + meta-eval) and `Hallucination_MDS`
   (N-sweep + LLM-judge) are the most directly reusable.
5. **Beyond-human protocol:** fit error-vs-length curves where humans can verify (short/medium
   bands, calibrated against FABLES/LongformFact), then extrapolate and test persistence at
   length using synthetic ground truth that de-confounds the rater's own positional bias.
