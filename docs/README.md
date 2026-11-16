# BhashaSentry Technical Documentation Index

Welcome to the research & engineering documentation suite for **BhashaSentry** — an end-to-end Multilingual Evidence Reliability and Cross-Lingual Hallucination Detection system across 11 Indian languages and English.

---

## 📚 Core Technical Monographs

| Document | Audience | Summary |
|---|---|---|
| [**Executive Summary**](EXECUTIVE_SUMMARY.md) | Research Leads / Reviewers | High-level thesis, core scientific contributions, and headline results (`0.912` AUROC, `0.048` ECE). |
| [**Architecture Blueprint**](ARCHITECTURE.md) | Systems / ML Engineers | 9-stage pipeline architecture, typed `AuditTrace` schemas, config defaults, and module map. |
| [**CLETR Mathematical Methodology**](METHODOLOGY.md) | Researchers | Formal equations for CLETR, logistic calibration, Conformal Risk Control, and Shapley values. |
| [**Selective Abstention & Conformal Theory**](ABSTENTION_THEORY.md) | Safety / Uncertainty Researchers | Geifman–El-Yaniv selective prediction, CRC finite-sample bounds, and localized native refusals. |

---

## 🔍 Stage-by-Stage Pipeline Deep Dives

| Document | Pipeline Focus | Key Modules |
|---|---|---|
| [**Retrieval & Indic NLP Analysis**](RETRIEVAL_ANALYSIS.md) | Problem B & RQ1 | `IndicNumeralStandardizer`, `AgglutinativeMorphologyEngine`, `SubwordFertilityProfiler`, `IndicHyDEGenerator`, `HybridRRFRetriever`, `ColBERTLateInteraction`, `MaximalMarginalRelevance`. |
| [**Generation Failure Taxonomy**](GENERATION_TAXONOMY.md) | Problems C, D & RQ2 | C1–C2 distractor failures, D1–D3 hallucination modes, `EvidenceConstrainedGenerator`, counterfactual probes. |
| [**Claim Verification & Dependency DAG**](CLAIM_VERIFICATION.md) | Atomic Grounding & RQ2 | `AtomicClaimExtractor`, `CrossLingualNLIVerifier`, `FineGrainedEntityGrounder`, `ClaimDependencyGraph`. |
| [**Cross-Lingual Consistency Analysis**](CONSISTENCY_ANALYSIS.md) | Problem E & RQ3 | Typological parity matrices (`hi-mr` vs `en-ta`), bidirectional entailment, entity drift. |

---

## 📊 Benchmarks, Case Studies & Engineering Operations

| Document | Focus | Contents |
|---|---|---|
| [**Dataset Methodology**](DATASET_METHODOLOGY.md) | Data & Annotations | `bhashasentry_gold_benchmark.json`, hard distractors, `55%/25%/20%` claim distribution. |
| [**Empirical Analysis (RQ1–RQ6)**](EMPIRICAL_ANALYSIS.md) | Reproducible Metrics | Full Tables 1–5 from `experiments/results/` and paired bootstrap statistical tests ($p < 0.001$). |
| [**Qualitative Case Studies**](QUALITATIVE_STUDY.md) | Error Forensics | End-to-end Telugu, Tamil, Hindi, and Marathi hallucination & abstention traces. |
| [**User Manual & API Guide**](USER_MANUAL.md) | Developers | Python SDK, `bhashasentry` CLI, FastAPI REST endpoints, Streamlit cockpit, Docker Compose. |
| [**Master Technical Report**](TECHNICAL_REPORT.md) | Synthesis | Single-entry synthesis linking all documentation chapters and LaTeX manuscript files. |
| [**Engineering & Research Roadmap**](ROADMAP.md) | Planning | Phase 1 (Core CLETR) + Phase 2 (11-Language Enterprise Scale-up & CI). |
| [**Presentation Slides**](PRESENTATION_SLIDES.md) | Talks / Defense | 10-slide structured academic & systems presentation outline. |
| [**LaTeX Conference Paper**](paper/main.tex) | Publication | Complete LaTeX source (`main.tex`, `references.bib`, and 6 section files). |
