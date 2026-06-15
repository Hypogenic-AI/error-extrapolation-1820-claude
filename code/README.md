# Cloned Repositories

Four repositories cloned (shallow, `--depth 1`) for **Error Extrapolation**. Each ships
benchmark data and/or evaluation code directly usable by the experiment runner. The data
files inside these repos are the project's **human-annotated faithfulness ground truth**
(see `../datasets/README.md`, Group B).

---

## 1. longformfact — `code/longformfact/` (most useful)
- **URL:** https://github.com/meetdavidwan/longformfact
- **Paper:** On Positional Bias of Faithfulness for Long-form Summarization (2410.23609)
- **Purpose:** Benchmark + meta-evaluation of faithfulness metrics across **8 human-annotated
  long-form summarization datasets**; positional-bias / order-perturbation analysis.
- **Key paths:**
  - `data/metric_benchmark/*.jsonl` — model summaries + human `faithfulness` labels (keys:
    `id, documents, document, summary, model, faithfulness, ranking`).
  - `data/generation/*.jsonl` — generation-set inputs/summaries.
  - `src/` — metric scoring (MiniCheck, GPT-4o full-context), aggregation strategies.
  - `prompts/` — auto-rater prompts.
- **Use for project:** primary faithfulness ground truth; reusable metric/aggregation code;
  order-sensitivity diagnostics.

## 2. FABLES — `code/FABLES/`
- **URL:** https://github.com/mungg/FABLES
- **Paper:** FABLES (2404.01261)
- **Purpose:** Claim-level human faithfulness + content-selection annotations for book-length
  (>100k-token) summaries — the beyond-human regime anchor.
- **Key paths:** `data/FABLES.json` (unzipped from `FABLES.json.zip`; nested
  `{"FABLES": {book: {MODEL: [claims]}}}`), `parsing_FABLE.py`, `booklist.md` (the 26 books).
- **Use for project:** error-type taxonomy with frequencies; testbed for auto-rater-vs-human
  divergence at length. (Book text not included — copyright.)

## 3. MiddleSum — `code/MiddleSum/`
- **URL:** https://github.com/ntunlp/MiddleSum
- **Paper:** On Context Utilization in Summarization (2310.10570)
- **Purpose:** 225-example benchmark with salient info concentrated in the **middle** of the
  source — a stress test for lost-in-the-middle error growth.
- **Key paths:** `MiddleSum/MiddleSum/middlesum.jsonl` (keys: `source, label, dataset`),
  `src/`, `requirements.txt`.

## 4. Hallucination_MDS — `code/Hallucination_MDS/`
- **URL:** https://github.com/megagonlabs/Hallucination_MDS
- **Paper:** From Single to Multi (2410.13961)
- **Purpose:** Multi-document summarization hallucination benchmark with a clean **#documents
  axis (N=2,3,4,5,10)** — directly a length sweep by document count.
- **Key paths:** `data/SummHay_{news,conv}/preprocessed/.../combinations-{N}/topic_*.json`,
  `data/SummHay_*/insights.csv`, `src/`, `scripts/`, `configs/`, `environment.yml`.
- **Use for project:** isolates the document-count length axis; insight-coverage / recall /
  abstention metrics; LLM-as-judge evaluation code.

---

## Other repositories referenced (not cloned — clone if needed)
| Repo | URL | From paper |
|------|-----|-----------|
| CAHM | github.com/Leonard907/CAHM | Context-Aware Hierarchical Merging (2502.00977) |
| positional-bias-shift | github.com/bveseli/positional-bias-shift | Positional Biases Shift (2508.07479) |
| TooConsistent-to-Detect | github.com/Tan-Hexiang/TooConsistent-to-Detect | Too Consistent to Detect (2505.17656) |
| LongDocSum | github.com/luyang-huang96/LongDocSum | Efficient Attentions / GovReport (2104.02112) |

## Environment notes
- Each repo has its own deps (`requirements.txt` / `environment.yml`). Install selectively
  into the workspace venv (`uv pip install ...`) only what the experiment needs; do not run
  their `environment.yml` wholesale (some pin heavy/old versions).
- The shallow `.git` dirs and large `data/` subtrees are git-ignored at the workspace root.
