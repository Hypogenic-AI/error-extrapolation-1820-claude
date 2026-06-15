# Literature Review — Error Extrapolation

**Research hypothesis.** How do the *types* and *rates* of errors LLMs make when
summarizing large amounts of data change as document length increases? Which error
types remain stable and which grow with length, and do these trends persist in
regimes where humans cannot perform the same task?

This review synthesizes 13 papers gathered for the project (12 deep-read). It is
organized around the three sub-questions of the hypothesis: (1) the *taxonomy* of
summarization errors, (2) how each error type *scales with length*, and (3) the
*beyond-human / scalable-oversight* regime.

---

## 1. Research Area Overview

LLM summarization errors are studied under two umbrellas (taxonomy from Huang et al.
2023, *A Survey on Hallucination in LLMs*):

- **Faithfulness errors** — the summary contradicts or is unsupported by the source
  (instruction / context / logical inconsistency). This is the dominant concern for
  *summarization*, because the "ground truth" is the source document.
- **Factuality errors** — the summary contradicts world knowledge (entity-error,
  relation-error, fabrication, overclaim).
- **Content-selection errors** — not hallucinations per se, but *omission*,
  *over-/under-emphasis*, *chronology*, *vagueness/genericness*, *repetition*
  (FABLES, Kim et al. 2024).

The recurring length-related phenomenon across the literature is **positional bias**:
the **lost-in-the-middle / "middle-curse"** U-shape (faithful at the beginning and end
of a long input, error-prone in the middle), plus **lead bias** (over-reliance on the
start) and **recency / end-focus bias**. The open frontier — directly the project's
hypothesis — is charting *which* error categories grow vs. stay flat as length
increases, and whether automated evaluation remains trustworthy when inputs exceed what
humans can feasibly check.

---

## 2. How Errors Scale With Length — the Core Synthesis

The literature does **not** show a single monotonic "more length → more errors" law.
Instead it decomposes into error types with **opposite** length trajectories. This is
the central, experiment-shaping finding for the project.

### 2a. Error types that GROW with length
| Error type | Evidence | Source |
|---|---|---|
| **Recency / end-over-emphasis** (summary over-weights the document's end) | ≥20% of Claude-3-Opus book summaries over-emphasize endings; SummHay (≈88k words): bottom-ordering faithfulness 84.6 vs top 62.7 (21.9-pt gap) | FABLES; LongformFact |
| **Lost-in-the-middle (middle content errors)** | U-shaped faithfulness on ArXiv/PubMed/MultiNews; middle documents least faithful; "middle-curse" replicated across 6 LLMs × 10 datasets | LongformFact; Context Utilization; Survey |
| **Omission / coverage loss** | Macro-recall drops up to ~33% as input docs grow N=2→10; key events omitted in 33–65% of book summaries | From-Single-to-Multi; FABLES |
| **Hallucinate-at-the-last (output-length effect)** | Faithfulness stable for 50-word summaries but drops sharply in the final bin of 200/800-word summaries (sensitivity up to 5.5); driven by *output* length, **not** input length | Hallucinate-at-the-Last |
| **Compounding errors in hierarchical merging** | Recursive merge of >100k-token inputs amplifies hallucination; errors compound across merge depth | Context-Aware Hierarchical Merging |
| **Abstention failure** | Models fabricate summaries of non-existent topics more often as #docs grows; refusal rate declines with N | From-Single-to-Multi |

### 2b. Error types that stay STABLE (or shrink) with length
| Error type | Evidence | Source |
|---|---|---|
| **Per-claim hallucination/fabrication RATE** | Roughly flat ±5% as input docs grow N=2→10 (only gemini-1.5-flash +10%); fabrication only 0–9% of insights | From-Single-to-Multi |
| **Factuality error rate** | Short vs long summaries 16.3% vs 15.2% (not significant); factuality detection degrades by *domain*, not length | CREAM |
| **Deletion errors** | Smallest and roughly stable (~2–3.5%) across input 1k→10k tokens | Efficient Attentions (GovReport) |
| **Chronological / ordering errors** | *Decrease* with larger context (50–61% in small-context models → 33% in Claude-3-Opus) | FABLES |
| **Hallucination from truncation** | Reading *more* input monotonically *reduces* hallucination (GovReport 15.2%→11%; PubMed 20.1%→3.5% as MaxLen 1k→10k) — truncation, not length per se, drives fabrication of unseen late-document content | Efficient Attentions |
| **Self-consistent errors** | Stable / slightly *grow* as model scale increases, while inconsistent errors shrink — i.e. resistant to scaling | Too-Consistent-to-Detect |

### 2c. Length is multi-dimensional — three distinct "length" axes
A crucial methodological lesson: papers operationalize "length" differently, and the
trends differ by axis. An Error Extrapolation experiment must control which axis it sweeps.
1. **Absolute input length / #tokens** (Efficient Attentions: 1k→10k; Context Utilization: 2k→12k).
2. **Number of input documents N** (From-Single-to-Multi: N=2→10; LongformFact adds docs).
3. **Relative input length** `Lrel = input_len / context_window` (Positional-Biases-Shift):
   lost-in-the-middle is strongest at `Lrel ≤ 0.5` (peak ~0.25) and **vanishes** as
   `Lrel → 1`, where ordering becomes distance-based (last > middle > first). This
   reconciles why <6k-token studies see LiM but >100k-token studies do not.
4. **Output (summary) length** (Hallucinate-at-the-Last): drives end-of-output errors
   independently of input length.

The apparent contradictions in the literature (U-shape vs. lead bias vs. recovery)
dissolve once these axes are separated — a key design constraint for the project.

---

## 3. Beyond-Human / Scalable-Oversight Regime

The hypothesis's most novel clause — *do trends persist where humans cannot perform the
task?* — is directly addressed by several papers:

- **Human evaluation becomes infeasible at length.** FABLES: ~11 hours/book, $40/summary,
  $5.2k total for 26 books. Context-Aware Hierarchical Merging: $200–250/book, 10 hrs/annotator,
  so they human-validated metrics on **one** book only. From-Single-to-Multi limited its human
  error-taxonomy to N=2. This *is* the regime the hypothesis targets.
- **Auto-raters are the only scalable option but they fail / are biased at length.**
  - FABLES: **no** LLM auto-rater correlates strongly with humans; the best (Claude-3-Opus
    reading the *entire* book, needle-in-haystack style) reaches only **58.2 F1 on Unfaithful**
    claims; retrieve-then-verify (FActScore-style) "completely fails." 50.2% of unfaithful
    claims need *indirect multi-hop* reasoning to refute — exactly what gets harder at length.
  - Context Utilization: GPT-3.5 evaluator itself suffers the middle-curse, so it "may not
    accurately evaluate" middle-salient content; SummaC/GPT-3.5 correlations **flip sign** on
    long inputs. **Auto-raters inherit the same positional failures they are meant to detect.**
  - CREAM: explicitly frames automated eval as scalable oversight ("human evaluators may
    struggle to assess superhuman AI outputs"). Completeness correlation collapses from 0.95
    (short news) to ~0.5 (long meetings, 556.8 turns avg) with strong self-bias; but **factuality**
    error rate stays length-stable (16.3% vs 15.2%).
  - Too-Consistent-to-Detect: consistency-based detectors (a common auto-rater heuristic) fall
    to/below random (AUROC ≤ 0.5) on self-consistent errors, which *grow* with scale.
- **Validation-of-the-validator partially works.** LongformFact and Hallucinate-at-the-Last
  show that with the *right* protocol (full-context GPT-4o / MiniCheck over atomic facts,
  natural document boundaries) auto-raters reach ~94% human agreement on shorter slices —
  but coverage/completeness judgments and book-length faithfulness remain unreliable.

**Implication for the project:** the experiment can extrapolate error trends into the
beyond-human regime only by (a) using auto-raters/synthetic-ground-truth that are themselves
validated against humans in the verifiable regime, and (b) explicitly testing whether the
auto-rater's *own* length/position bias confounds the measured trend. The "extrapolation"
framing is apt: fit error-vs-length curves where humans can verify, then test persistence
where they cannot.

---

## 4. Key Papers (condensed)

1. **FABLES** (Kim et al., 2024, arXiv 2404.01261) — First large-scale *human* faithfulness
   eval on book-length (>100k-token) summaries; 3,158 claim annotations, 26 books, 5 LLMs.
   Error taxonomy (claim-type: state 38.6% / event 31.5% / cause-effect / high-level /
   introspection; content-selection: omission / chronology / over-emphasis). Auto-raters fail.
   **Code+data:** github.com/mungg/FABLES.
2. **On Positional Bias of Faithfulness for Long-form Summarization** (Wan et al., 2024, 2410.23609)
   — U-shaped faithfulness; faithfulness first *decreases* then *recovers* (end-focus) as docs are
   added; **LongformFact** benchmark = 8 human-annotated datasets + meta-eval of faithfulness metrics.
   **Code+data:** github.com/meetdavidwan/longformfact.
3. **On Context Utilization in Summarization** (Ravaut et al., 2023, 2310.10570) — middle-curse in
   abstractive summarization across 6 LLMs/10 datasets/5 metrics; **MiddleSum** benchmark (225 ex);
   no benefit beyond 4k tokens for open models; evaluator inherits the bias.
   **Code+data:** github.com/ntunlp/MiddleSum.
4. **Hallucinate at the Last** (Yang et al., 2025, 2505.15291) — hallucinations concentrate at the
   *end of the output*; driven by output length, not input; tied to attention concentration on the
   final generated sentence (~3× attention). Datasets: Wikipedia/arXiv/PubMed/GovReport.
5. **From Single to Multi** (Belem et al., 2024, 2410.13961) — multi-doc summarization; sweeps N=2→10;
   **hallucination rate roughly flat (±5%)** but **recall drops ~33%** and abstention collapses; error
   taxonomy (pedantic / instruction-inconsistency / context-inconsistency / fabrication).
   **Code+data:** github.com/megagonlabs/Hallucination_MDS.
6. **SliSum** (Li et al., 2024, 2407.21443) — sliding-window + self-consistency mitigation; baseline
   FactCC declines with length while SliSum stays stable; faithfulness gain *positively correlated*
   with length. Length-controlled CNN/DM, XSum, arXiv, PubMed.
7. **Context-Aware Hierarchical Merging** (Ou & Lapata, 2025, 2502.00977) — recursive merging of
   >100k-token inputs compounds hallucination; context augmentation mitigates. Multi-LexSum (legal,
   ~156k tok), SuperSummary (book, ~133k tok). **Code:** github.com/Leonard907/CAHM.
8. **Positional Biases Shift as Inputs Approach Context Window Limits** (Veseli et al., 2025, 2508.07479)
   — LiM strongest at `Lrel ≤ 0.5`, vanishes at `Lrel → 1`; argues for *relative*-length evaluation.
   **Code:** github.com/bveseli/positional-bias-shift.
9. **Too Consistent to Detect** (Tan et al., 2025, 2505.17656) — self-consistent errors stay/grow with
   model scale and defeat consistency-based detectors (AUROC ≤ 0.5); cross-model probe helps.
   **Code:** github.com/Tan-Hexiang/TooConsistent-to-Detect.
10. **Efficient Attentions for Long Document Summarization** (Huang et al., 2021, 2104.02112) — introduces
    **GovReport**; reading more input *reduces* hallucination (truncation drives fabrication of unseen
    late content); errors concentrate in *later* source sections; APES_src source-based auto-rater.
11. **A Survey on Hallucination in LLMs** (Huang et al., 2023, 2311.05232) — taxonomy + causes
    (data/training/inference); middle-curse attributed to RoPE long-term decay + salient-info-at-edges.
12. **CREAM** (2024, 2409.10883) — reference-free ELO eval for long meeting summarization; completeness
    correlation collapses with length, factuality stays stable; explicit scalable-oversight framing.

---

## 5. Standard Baselines, Datasets, and Metrics

**Datasets used across the literature (by length band):**
- *Short:* CNN/DM, XSum, MultiNews, MultiXScience, REALSumm.
- *Medium-long:* arXiv, PubMed (`ccdv/...-summarization`), GovReport (~9.4k words), QMSum (556 turns), SummScreenFD, DiverseSumm, ChemSumm.
- *Very long / book-length:* SQuALITY, BookSum, SuperSummary, Multi-LexSum (~156k tok), FABLES books (~121k tok), SummHay (multi-doc, ~88k words).
- *Annotated faithfulness benchmarks (ready to use):* LongformFact (8 datasets, human labels + model summaries), FABLES (claim-level human labels), MiddleSum (225, middle-salient), Hallucination_MDS (SummHay-News/Conv, N=2..10 combinations).

**Common faithfulness / error metrics:**
- *Entailment / NLI-based:* SummaC, AlignScore, MiniCheck (Bespoke-MiniCheck-7B), FactCC.
- *Atomic-fact decomposition:* FActScore, PRISMA (FACT-PREC/REC), FineSurE, A3CU.
- *QA-based:* APES / APES_src (source-grounded), QAGS, QuestEval.
- *LLM-as-judge:* GPT-4o full-context faithfulness; ELO/pairwise (CREAM) for the no-reference regime.
- *Reference-based (informativeness):* ROUGE-1/2/L, BERTScore.
- *Positional diagnostics:* per-bin faithfulness + **sensitivity** = (mean early bins − last bin); order-perturbation sensitivity; LiMi/PriMi/ReCi intensities (first/middle/last accuracy).

---

## 6. Gaps and Opportunities (what the project can contribute)

1. **No paper systematically sweeps a single length axis while decomposing error *type*
   trajectories.** Existing work fixes a length band (FABLES) or sweeps one axis for one
   metric. The project's novelty: a controlled length sweep producing per-error-type
   rate-vs-length curves ("which grows, which is flat").
2. **The beyond-human persistence question is asserted but not tested.** Papers note humans
   can't verify at length and then *switch* to auto-raters — none rigorously checks whether
   the *error-vs-length trend* extrapolated from the verifiable regime still holds where only
   auto-raters (or synthetic ground truth) are available. This is the project's signature contribution.
3. **Auto-rater length-confound is acknowledged but rarely controlled.** Measuring an error
   trend with a rater that has its *own* positional bias is circular; the project should
   explicitly de-confound (e.g., synthetic documents with known inserted/needle facts, or
   raters validated per length band).
4. **"Length" must be reported on a controlled axis** (absolute tokens, #docs, `Lrel`, output
   length) — mixing them produces the literature's apparent contradictions.

---

## 7. Recommendations for Our Experiment

- **Recommended datasets:** (a) `ccdv/govreport-summarization`, `ccdv/arxiv-summarization`,
  `ccdv/pubmed-summarization` for a *controlled absolute-length sweep* with reference summaries
  (already sampled in `datasets/`); (b) **LongformFact** (`code/longformfact/data`) and
  **FABLES** (`code/FABLES/data`) for *human-validated faithfulness ground truth* anchoring the
  verifiable regime; (c) **Hallucination_MDS** (`code/Hallucination_MDS/data`) for a clean
  *N-documents* axis (N=2..10); (d) **MiddleSum** for middle-salient stress tests. Construct
  controllable length via truncation/concatenation or synthetic needle insertion to isolate one axis.
- **Recommended baselines / methods:** single-pass long-context summarization vs. SliSum
  (sliding-window+self-consistency) vs. hierarchical merging (CAHM) — these bracket the
  mitigation space and have known opposite length behaviors to test against.
- **Recommended metrics:** primary faithfulness = **MiniCheck** and/or **AlignScore/SummaC**
  over atomic facts (cheap, scalable, validated); add **per-bin faithfulness + sensitivity**
  for positional decomposition; **recall/coverage** (FACT-REC, A3CU) for omission; **abstention
  rate** for fabrication-of-nonexistent. Report each error *type* separately vs. length.
- **Methodological musts:** (1) fix and report the length axis; (2) prefer `Lrel` when comparing
  models with different context windows; (3) validate the auto-rater against FABLES/LongformFact
  human labels in the short/verifiable band, then *extrapolate* and test persistence at length;
  (4) use synthetic ground-truth (inserted facts) to de-confound rater bias in the beyond-human band;
  (5) separate input-length effects from output-length effects (Hallucinate-at-the-Last).
