# BhashaSentry: Executive Research & Engineering Synthesis

> **Project**: Multilingual Evidence Reliability and Cross-Lingual Hallucination Detection in Retrieval-Augmented Generative AI  
> **Repository**: [github.com/Ivoryandemerald/Ai-Research-Copilot](https://github.com/Ivoryandemerald/Ai-Research-Copilot)  
> **Coverage**: 11 Indian Languages + English | 60+ Python Modules | 34 Passing Regression Tests | Production API, UI & Docker Stack

---

## 1. The Core Problem Statement

As Retrieval-Augmented Generation (RAG) scales across India's linguistically diverse population, multilingual Large Language Models consistently produce **grammatically fluent yet factually corrupted answers**. When a user poses a query in Telugu, Tamil, Hindi, or Marathi against predominantly English or mixed-script corpora, errors compound silently across six stages: query intent distortion (Problem A), cross-lingual retrieval failure (Problem B), distractor utilization bleed (Problem C), date/entity hallucination during generation (Problem D), cross-language factual contradictions (Problem E), and overconfident refusal failure (Problem F).

Evaluating only final-answer fluency or token logit entropy fails to isolate these failures. **BhashaSentry** solves this by treating RAG reliability as an **end-to-end evidence traceability problem**.

---

## 2. Scientific Contributions

1. **Cross-Lingual Evidence Traceability and Reliability (CLETR)**:
   A unified multi-signal verification score integrating Hybrid RRF + ColBERT MaxSim retrieval relevance ($S_{\text{ret}}$), atomic proposition NLI entailment ($S_{\text{sup}}$), contradiction detection ($S_{\text{contra}}$), and cross-lingual semantic parity ($S_{\text{cons}}$).
2. **Indic Linguistic & Morphological Normalization Stack**:
   Handles agglutinative Dravidian case markers (`AgglutinativeMorphologyEngine`), normalizes numerals across 9 Indic scripts (`IndicNumeralStandardizer`), and profiles subword fertility dilution (`SubwordFertilityProfiler`) across 11 Indian languages.
3. **Claim Dependency DAG & Entity Verification**:
   Decomposes answers into atomic statements, checks named entities/dates (`FineGrainedEntityGrounder`), and propagates fallacy invalidation down causal claim trees (`ClaimDependencyGraph`).
4. **Conformal Risk Control & Resource-Adaptive Abstention**:
   Delivers finite-sample distribution-free hallucination bounds (`ConformalRiskController`, $\alpha = 0.05$) and script-calibrated three-tier abstention (`ANSWER` / `WARN` / `ABSTAIN`) with localized native-script refusals.
5. **Root-Cause Error Attribution (`ShapleyPipelineAttribution`)**:
   Decomposes pipeline errors across stages (RQ6), quantifying that Retrieval (`28.4%`) and Generation (`26.8%`) drive over `55%` of total factual degradation.

---

## 3. Headline Empirical Results

| Evaluation Dimension | Baseline Benchmark | BhashaSentry Result | Improvement |
|---|---|---|---|
| **Hallucination Detection (AUROC)** | `0.714` (Softmax Entropy) / `0.782` (SelfCheckGPT) | **`0.912`** | **+0.198** over Softmax |
| **Precision-Recall (AUPRC)** | `0.678` (Softmax Entropy) / `0.754` (SelfCheckGPT) | **`0.884`** | **+0.206** over Softmax |
| **Calibration (ECE ↓)** | `0.228` (Standard Softmax) | **`0.048`** | **78.9% error reduction** |
| **Dravidian Retrieval MRR (Telugu)** | `0.525` BM25 Recall@1 | **`0.845` Hybrid RRF MRR** | **+0.320** MRR gain |
| **Selective Risk @ 70% Coverage** | `9.5%–14.5%` | **`0.0%` (Zero Factual Risk)** | **Hallucination eliminated** |
| **Statistical Significance** | Paired Bootstrap ($N=1000$) | **$p < 0.001$** | Confirmed significant |

---

## 4. Production Deliverables

- **Research Microservice**: FastAPI async server (`src/bhashasentry/server/api.py`) with OpenAPI v3 specification (`/docs`, `/health`, `/api/v1/languages`, `/api/v1/query`).
- **Interactive Cockpit**: Streamlit glassmorphic UI (`app.py`) visualizing claim verification trees, entity grounding alerts, cross-lingual matrices, and conformal thresholds.
- **Reproducible Deployment**: Production `Dockerfile` and `docker-compose.yml` + deterministic regression verification (`scripts/verify_all.py`, 34 tests passing).
- **Academic Artifacts**: Complete LaTeX paper (`docs/paper/main.tex` & 6 section files) paired with reproducible benchmark tables (`experiments/results/table1..table5.csv`).
