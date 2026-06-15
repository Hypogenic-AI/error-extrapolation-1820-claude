# Downloaded Papers

13 PDFs gathered for **Error Extrapolation** (how LLM summarization error types/rates
scale with document length, and whether trends persist beyond human-verifiable regimes).
Detailed per-paper extractions (error taxonomies, length findings, datasets, metrics) are
in `../literature_review.md`.

| # | File | Title | Year | arXiv | Why relevant |
|---|------|-------|------|-------|--------------|
| 1 | `2404.01261_FABLES_booklength_faithfulness.pdf` | FABLES: Faithfulness & Content Selection in Book-Length Summarization | 2024 | 2404.01261 | Human error taxonomy + faithfulness in >100k-token regime; auto-raters fail (beyond-human anchor) |
| 2 | `2410.23609_positional_bias_faithfulness_longform.pdf` | On Positional Bias of Faithfulness for Long-form Summarization | 2024 | 2410.23609 | U-shaped faithfulness vs length; LongformFact benchmark + metric meta-eval |
| 3 | `2310.10570_context_utilization_summarization.pdf` | On Context Utilization in Summarization with LLMs | 2023 | 2310.10570 | Middle-curse in abstractive summ; MiddleSum; evaluator inherits bias |
| 4 | `2505.15291_Hallucinate_at_the_Last_longdoc.pdf` | Hallucinate at the Last in Long Response Generation | 2025 | 2505.15291 | Errors grow at end of *output*; isolates output-length from input-length |
| 5 | `2410.13961_From_Single_to_Multi_MDS_hallucination.pdf` | From Single to Multi: Hallucinate in Multi-Document Summarization | 2024 | 2410.13961 | Sweeps N=2→10; hallucination rate flat but recall drops; abstention collapses |
| 6 | `2407.21443_SliSum_sliding_faithfulness.pdf` | Improving Faithfulness via Sliding Generation & Self-Consistency (SliSum) | 2024 | 2407.21443 | Mitigation whose gain grows with length; length-controlled experiments |
| 7 | `2502.00977_Context_Aware_Hierarchical_Merging.pdf` | Context-Aware Hierarchical Merging for Long Doc Summarization | 2025 | 2502.00977 | Merging compounds errors for >100k-token inputs; Multi-LexSum/SuperSummary |
| 8 | `2508.07479_Positional_Biases_Shift_Context_Window_Limits.pdf` | Positional Biases Shift as Inputs Approach Context Window Limits | 2025 | 2508.07479 | Relative-length `Lrel` framing; reconciles LiM contradictions |
| 9 | `2505.17656_Too_Consistent_to_Detect_self_consistent_errors.pdf` | Too Consistent to Detect: Self-Consistent Errors in LLMs | 2025 | 2505.17656 | Self-consistent errors stable/grow with scale; defeat consistency detectors |
| 10 | `2104.02112_Efficient_Attentions_GovReport.pdf` | Efficient Attentions for Long Document Summarization | 2021 | 2104.02112 | Introduces GovReport; reading more input reduces hallucination; APES_src rater |
| 11 | `2311.05232_Survey_Hallucination_LLM_taxonomy.pdf` | A Survey on Hallucination in LLMs (Taxonomy) | 2023 | 2311.05232 | Canonical factuality/faithfulness taxonomy; middle-curse causes (RoPE) |
| 12 | `2409.10883_CREAM_meeting_summarization_eval.pdf` | CREAM: ELO-Ranked Eval for Meeting Summarization | 2024 | 2409.10883 | Scalable-oversight framing; completeness corr collapses w/ length, factuality stable |
| 13 | `2104.02112_...` see #10 | (GovReport dataset paper, same as #10) | | | |

> Note: rows 10 and 13 reference the same PDF (the GovReport / Efficient Attentions paper).
> 12 distinct papers were deep-read; the table lists the 12 unique works.

## Re-downloading
All from arXiv: `curl -sL https://arxiv.org/pdf/<ID>.pdf -o papers/<name>.pdf`.
Discovery used the paper-finder service (`.claude/skills/paper-finder/scripts/find_papers.py`)
plus arXiv API title resolution.
