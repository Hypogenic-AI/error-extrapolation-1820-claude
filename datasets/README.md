# Datasets

Datasets for **Error Extrapolation** — measuring how LLM summarization error types/rates
change with document length. Large raw data is **not** committed to git (see `.gitignore`);
each dataset below has download/loading instructions and a small `samples.json`.

Two groups: **(A)** length-sweep corpora with reference summaries (download from HuggingFace),
and **(B)** human-annotated faithfulness benchmarks that ship inside the cloned repos in
`../code/` (already on disk — no download needed).

---

## Group A — Length-sweep corpora (HuggingFace, sampled here)

These give documents spanning a wide length range with expert/reference summaries — ideal for
a **controlled absolute-length sweep**. We streamed 20 rows of each and saved 5 to `samples.json`.

| Name | HF id | Doc col / Sum col | Doc length (sampled words, median [min–max]) | Use |
|------|-------|-------------------|-----------------------------------------------|-----|
| GovReport | `ccdv/govreport-summarization` | `report` / `summary` | 5994 [2811–16506] | Long gov reports; clean length variation |
| arXiv | `ccdv/arxiv-summarization` | `article` / `abstract` | 4367 [604–21913] | Widest length range; sci papers |
| PubMed | `ccdv/pubmed-summarization` | `article` / `abstract` | 2479 [0–8118] | Biomedical; shorter band |

### Download
```python
from datasets import load_dataset
# Full splits (each is hundreds of MB):
ds = load_dataset("ccdv/govreport-summarization")      # train/validation/test
ds.save_to_disk("datasets/govreport_full")
# Or stream to avoid large downloads / to build a length-binned subset:
ds = load_dataset("ccdv/arxiv-summarization", split="train", streaming=True)
for row in ds:
    doc, summ = row["article"], row["abstract"]   # arxiv/pubmed use article/abstract
    ...
```
GovReport uses columns `report`/`summary`; arXiv and PubMed use `article`/`abstract`.

### Loading the saved samples
```python
import json
rows = json.load(open("datasets/govreport/samples.json"))  # 5 truncated examples
```

---

## Group B — Human-annotated faithfulness benchmarks (in `../code/`, ready to use)

These are the *ground-truth* anchors for validating auto-raters in the verifiable regime and
for studying error types directly. They are small and already on disk inside the cloned repos.

| Benchmark | Path | Content | Length axis |
|-----------|------|---------|-------------|
| **LongformFact** | `code/longformfact/data/{generation,metric_benchmark}/*.jsonl` | 8 datasets (arxiv, pubmed, multinews, multixscience, qmsum, diversesumm, chemsumm, squality, longeval) with model summaries + human `faithfulness` labels + order `ranking` | per-document position; doc count |
| **FABLES** | `code/FABLES/data/FABLES.json` | 3,158 claim-level human faithfulness annotations; nested `book → model → claims`; 26 books, 5 LLMs | book-length (~121k tok) |
| **Hallucination_MDS** | `code/Hallucination_MDS/data/SummHay_{news,conv}/preprocessed/.../combinations-{2,3,4,5,10}/` | multi-doc inputs at N=2..10 with insight annotations (`insights.csv`) | **# input documents N** |
| **MiddleSum** | `code/MiddleSum/MiddleSum/middlesum.jsonl` | 225 examples (`source`/`label`/`dataset`) with salient info in the middle | middle-position stress |

### Loading examples
```python
import json
# LongformFact (jsonl): keys = id, documents, document, summary, model, faithfulness, ranking
recs = [json.loads(l) for l in open("code/longformfact/data/metric_benchmark/arxiv.jsonl")]

# FABLES (nested dict): FABLES.json -> {"canary":..., "FABLES": {book: {MODEL: [claim annotations]}}}
fab = json.load(open("code/FABLES/data/FABLES.json"))["FABLES"]
books = list(fab.keys()); models = list(fab[books[0]].keys())

# MiddleSum (jsonl): keys = source, label, dataset
mid = [json.loads(l) for l in open("code/MiddleSum/MiddleSum/middlesum.jsonl")]
```
> FABLES distributes *annotations only*, not the copyrighted book text. To reproduce
> generation you must obtain the 26 books separately (see `code/FABLES/booklist.md`).

---

## Notes for experiment design
- Build a **length-binned** subset from Group A (e.g. bins at 1k/2k/4k/8k/16k input tokens)
  by filtering streamed rows on token count — isolates the *absolute-length* axis.
- Use Group B for the *#documents* axis (Hallucination_MDS) and for *human-validated* faithfulness
  labels to calibrate any auto-rater before extrapolating to the beyond-human band.
- Consider **synthetic ground truth** (insert known facts / needles at controlled positions) to
  de-confound the auto-rater's own positional bias when measuring error-vs-length at extreme length.
