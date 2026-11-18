# BhashaSentry: Complete Technical Research Report

**Title**: *Multilingual Evidence Reliability and Cross-Lingual Hallucination Detection in Retrieval-Augmented Generative AI*  
**Principal Investigator**: Nani Toka (`honza.pavlosek@seznam.cz`)  
**Repository**: [github.com/Ivoryandemerald/Ai-Research-Copilot](https://github.com/Ivoryandemerald/Ai-Research-Copilot)  
**Target Domain**: 11 Indian Languages (`hi, te, ta, bn, mr, kn, ml, gu, or, pa`) + English (`en`)  

---

## Abstract

Multilingual Retrieval-Augmented Generation (RAG) systems routinely synthesize fluent responses in Indian languages while silently corrupting retrieved facts. When an Indic user submits a query—such as in Telugu or Tamil—and the retriever fetches English passages, end-to-end factual reliability degrades due to cross-lingual retrieval asymmetry, Dravidian agglutinative morphology, high subword fertility, distractor susceptibility, and uncalibrated confidence scores.

**BhashaSentry** introduces a full-pipeline auditing framework anchored by the **Cross-Lingual Evidence Traceability and Reliability (CLETR)** metric, **Claim Dependency DAG propagation**, **Conformal Risk Control**, and **Shapley stage attribution**. On the `bhashasentry_v1_eval` benchmark (`N = 120` curated traces), CLETR achieves **`0.912` AUROC** (vs. `0.714` softmax entropy), reduces Expected Calibration Error to **`0.048`** (vs. `0.228`), and delivers **`0.0%` factual risk at `70%` selective coverage**.

---

## 1. Documentation & Chapter Directory

This master technical report unifies the formal specifications across the repository's research monographs:

| Chapter | Document | Primary Topics Covered |
|---|---|---|
| **Ch. 1** | [`EXECUTIVE_SUMMARY.md`](EXECUTIVE_SUMMARY.md) | Research thesis, headline metrics, and engineering deliverables. |
| **Ch. 2** | [`ARCHITECTURE.md`](ARCHITECTURE.md) | 9-stage inference flow, 11-package Python topology, Pydantic schemas, config defaults. |
| **Ch. 3** | [`METHODOLOGY.md`](METHODOLOGY.md) | Mathematical formulation of CLETR, logistic calibration, CRC, and Shapley values. |
| **Ch. 4** | [`DATASET_METHODOLOGY.md`](DATASET_METHODOLOGY.md) | Parallel corpus construction, hard distractors, claim annotations (`55% / 25% / 20%`). |
| **Ch. 5** | [`RETRIEVAL_ANALYSIS.md`](RETRIEVAL_ANALYSIS.md) | Problem B & RQ1: Indic numerals, Sandhi stemming, HyDE, Hybrid RRF, ColBERT MaxSim, MMR. |
| **Ch. 6** | [`GENERATION_TAXONOMY.md`](GENERATION_TAXONOMY.md) | Problems C & D, RQ2: Taxonomy (C1–C2, D1–D3), constrained citations, perturbations. |
| **Ch. 7** | [`CLAIM_VERIFICATION.md`](CLAIM_VERIFICATION.md) | Atomic proposition splitting, Cross-Lingual NLI rules, Entity Grounding, Claim DAG. |
| **Ch. 8** | [`CONSISTENCY_ANALYSIS.md`](CONSISTENCY_ANALYSIS.md) | Problem E & RQ3: Intra-family vs. cross-family parity matrices across 10 language pairs. |
| **Ch. 9** | [`ABSTENTION_THEORY.md`](ABSTENTION_THEORY.md) | Problem F, O6 & RQ5: Selective prediction, Conformal Risk Control proof, localized refusals. |
| **Ch. 10** | [`EMPIRICAL_ANALYSIS.md`](EMPIRICAL_ANALYSIS.md) | Complete Tables 1–5 across RQ1–RQ6 and paired bootstrap significance ($p < 0.001$). |
| **Ch. 11** | [`QUALITATIVE_STUDY.md`](QUALITATIVE_STUDY.md) | Real Indic failure traces (Telugu temporal swap, Tamil entity bleed, Hindi DAG cascade). |
| **Ch. 12** | [`USER_MANUAL.md`](USER_MANUAL.md) | Production SDK, CLI, FastAPI endpoints, Streamlit UI, Docker deployment. |

---

## 2. Summary of Key Empirical Findings (RQ1–RQ6)

1. **RQ1 (Retrieval)**: Sparse BM25 drops to `0.510–0.525` Recall@1 on Dravidian scripts; Hybrid RRF recovers macro MRR to **`0.867`** (`0.845` Telugu, `0.832` Tamil).
2. **RQ2 (Grounding)**: Citation-constrained prompting lowers ungrounded generation rates from `24.5%` to **`4.2%`**.
3. **RQ3 (Consistency)**: Cross-family contradictions reach `11.0%–11.5%` (`en-te`, `en-ta`) vs. `2.0%` intra-family (`hi-mr`) before CLETR filtering.
4. **RQ4 (Detection)**: Joint CLETR scoring reaches **`0.912` AUROC** and **`0.884` AUPRC**, beating Softmax Entropy (`0.714`) and SelfCheckGPT (`0.782`).
5. **RQ5 (Abstention)**: Conformal & calibrated thresholds achieve **`0.048` ECE** and **`0.0%` factual risk at `70%` coverage**.
6. **RQ6 (Attribution)**: Evidence Retrieval (`28.4%`) and Answer Generation (`26.8%`) drive **`55.2%`** of cumulative errors, followed by Utilization (`19.6%`) and Query Understanding (`11.2%`).

---

## 3. Academic Manuscript (LaTeX)

Full conference-formatted LaTeX sources are maintained under [`docs/paper/`](paper/):
- Master document: [`docs/paper/main.tex`](paper/main.tex)
- Bibliography: [`docs/paper/references.bib`](paper/references.bib)
- Sections: [`01_introduction.tex`](paper/sections/01_introduction.tex) through [`06_discussion.tex`](paper/sections/06_discussion.tex)
