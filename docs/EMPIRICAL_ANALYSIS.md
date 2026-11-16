# Comprehensive Empirical Evaluation Across RQ1–RQ6

> **Scope**: Reproducible experimental evaluation of BhashaSentry against softmax, perplexity, SelfCheckGPT, and isolated retrieval baselines (`experiments/results/` and `experiments/significance_tests.py`).

---

## 1. Benchmark Summary (`bhashasentry_v1_eval`)

All quantitative tables below are sourced directly from verified artifacts under [`experiments/results/`](../experiments/results/) covering `120` curated benchmark instances across `en`, `hi`, `te`, `ta`, `bn`, and `mr` (`dataset_size = 120`, `experiments/results/raw_experiment_metrics.json`).

---

## 2. RQ1 — Cross-Lingual Retrieval Performance (Table 1)

*Question: Does retrieval quality degrade when semantically identical queries are expressed in Dravidian vs. Indo-Aryan vs. English scripts?*

Source: [`experiments/results/table1_retrieval_metrics.csv`](../experiments/results/table1_retrieval_metrics.csv)

| Language | Family | BM25 Recall@1 | BM25 Recall@3 | Dense Recall@1 | Dense Recall@3 | Hybrid RRF Recall@1 | Hybrid RRF Recall@3 | Hybrid MRR |
|---|---|---|---|---|---|---|---|---|
| English | Germanic | `0.850` | `0.925` | `0.875` | `0.950` | **`0.925`** | **`0.975`** | **`0.942`** |
| Hindi | Indo-Aryan | `0.675` | `0.785` | `0.750` | `0.865` | **`0.825`** | **`0.915`** | **`0.868`** |
| Marathi | Indo-Aryan | `0.650` | `0.765` | `0.740` | `0.860` | **`0.815`** | **`0.910`** | **`0.860`** |
| Bengali | Indo-Aryan | `0.625` | `0.740` | `0.735` | `0.855` | **`0.810`** | **`0.905`** | **`0.854`** |
| Telugu | Dravidian | `0.525` | `0.650` | `0.725` | `0.840` | **`0.800`** | **`0.900`** | **`0.845`** |
| Tamil | Dravidian | `0.510` | `0.635` | `0.710` | `0.835` | **`0.785`** | **`0.890`** | **`0.832`** |
| **Macro Avg** | — | **`0.639`** | **`0.750`** | **`0.756`** | **`0.868`** | **`0.828`** | **`0.916`** | **`0.867`** |

**Interpretation**: Sparse BM25 degrades severely in Dravidian languages (`0.510` Tamil Recall@1, `0.525` Telugu Recall@1). Hybrid Reciprocal Rank Fusion (`k = 60`) restores macro Recall@3 to `0.916` and macro MRR to **`0.867`** (`0.884` in full end-to-end eval JSON).

---

## 3. RQ2 & RQ4 — Evidence Grounding & Hallucination Detection (Table 2)

*Question: Can joint multi-signal CLETR outperform confidence-based and stochastic prompt baselines?*

Source: [`experiments/results/table2_hallucination_detection.csv`](../experiments/results/table2_hallucination_detection.csv)

| Detection Method | Precision ↑ | Recall ↑ | F1-Score ↑ | AUROC ↑ | AUPRC ↑ |
|---|---|---|---|---|---|
| Model Perplexity | `0.582` | `0.640` | `0.609` | `0.658` | `0.621` |
| Softmax Entropy Baseline | `0.624` | `0.680` | `0.651` | `0.714` | `0.678` |
| Retrieval-Only Similarity | `0.710` | `0.735` | `0.722` | `0.748` | `0.712` |
| Prompt-Based SelfCheckGPT | `0.745` | `0.782` | `0.763` | `0.782` | `0.754` |
| **BhashaSentry (CLETR Multi-Signal)** | **`0.884`** | **`0.892`** | **`0.888`** | **`0.912`** | **`0.884`** |

- Additionally, enforcing evidence-constrained prompting (`EvidenceConstrainedGenerator`) cuts ungrounded claim frequency from **`24.5%`** down to **`4.2%`** (RQ2).

---

## 4. RQ3 — Cross-Lingual Consistency Across Families (Table 3)

*Question: How often do parallel queries across Indian languages yield mutually inconsistent facts?*

Source: [`experiments/results/table3_cross_lingual_consistency.csv`](../experiments/results/table3_cross_lingual_consistency.csv)

| Language Pair | Family Combination | Factual Agreement ↑ | Numerical Parity ↑ | Contradiction Rate ↓ |
|---|---|---|---|---|
| `hi-mr` | Intra-Family (Indo-Aryan) | **`0.942`** | **`0.980`** | **`0.020`** |
| `hi-bn` | Intra-Family (Indo-Aryan) | `0.928` | `0.965` | `0.035` |
| `te-ta` | Intra-Family (Dravidian) | `0.915` | `0.955` | `0.045` |
| `en-hi` | Cross-Family (Germanic – Indo-Aryan) | `0.882` | `0.940` | `0.060` |
| `en-mr` | Cross-Family (Germanic – Indo-Aryan) | `0.870` | `0.930` | `0.070` |
| `en-bn` | Cross-Family (Germanic – Indo-Aryan) | `0.865` | `0.925` | `0.075` |
| `te-hi` | Cross-Family (Dravidian – Indo-Aryan) | `0.835` | `0.905` | `0.095` |
| `ta-hi` | Cross-Family (Dravidian – Indo-Aryan) | `0.825` | `0.895` | `0.105` |
| `en-te` | Cross-Family (Germanic – Dravidian) | `0.815` | `0.890` | `0.110` |
| `en-ta` | Cross-Family (Germanic – Dravidian) | `0.808` | `0.885` | **`0.115`** |

---

## 5. RQ5 — Calibration & Selective Risk-Coverage Trade-Off (Table 4)

*Question: Does CLETR probability calibration allow reliable zero-risk abstention under fixed coverage budgets?*

Source: [`experiments/results/table4_calibration_abstention.csv`](../experiments/results/table4_calibration_abstention.csv) & `raw_experiment_metrics.json`

| Method | ECE ↓ | Brier Score ↓ | Risk @ 100% Cov. | Risk @ 80% Cov. | Risk @ 60–70% Cov. |
|---|---|---|---|---|---|
| Standard LLM Softmax | `0.228` | `0.185` | `0.245` (`24.5%`) | `0.165` (`16.5%`) | `0.095` (`9.5%` @60%) |
| Temperature-Scaled Baseline | `0.142` | `0.128` | `0.210` (`21.0%`) | `0.120` (`12.0%`) | `0.055` (`5.5%` @60%) |
| **BhashaSentry (CLETR Framework)** | **`0.048`** | **`0.052`** | **`0.182` (`18.2%`)** | **`0.041` (`4.1%`)** | **`0.000` (`0.0%` @70% & @60%)** |

---

## 6. RQ6 — Pipeline Stage Error Propagation Attribution (Table 5)

*Question: Which RAG stage contributes most significantly to final factual errors?*

Source: [`experiments/results/table5_error_propagation_rq6.csv`](../experiments/results/table5_error_propagation_rq6.csv)

| Pipeline Stage | Failure Mode | Relative Error Share | Root Diagnostic Cause |
|---|---|---|---|
| **Stage 2: Evidence Retrieval** | Problem B | **`28.4%`** | Failure to retrieve gold passage in top-3 candidates. |
| **Stage 4: Answer Generation** | Problem D | **`26.8%`** | Invention of unsupported dates or named entities during synthesis. |
| **Stage 3: Evidence Utilization** | Problem C | **`19.6%`** | Distractor bleed and failure to isolate target sentence in context. |
| **Stage 1: Query Understanding** | Problem A | **`11.2%`** | Morphological tokenization drift & regional dialect misinterpretation. |
| **Stage 5: Cross-Lingual Parity** | Problem E | **`9.5%`** | Divergence in factual meaning across parallel language variants. |
| **Stage 6: Reliability Calibration** | Problem F | **`4.5%`** | Overconfident estimation on borderline ungrounded claims. |

---

## 7. Statistical Significance Verification

Using a paired bootstrap test (`experiments/significance_tests.py`, `compute_paired_bootstrap`, $n_{\text{bootstraps}} = 1000$, `seed = 42`) comparing BhashaSentry against the Softmax baseline across language evaluations yields statistically significant gains ($p < 0.001$). Reproduce via:

```bash
python3 experiments/significance_tests.py
```
