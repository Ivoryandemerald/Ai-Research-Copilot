# BhashaSentry Engineering & Research Roadmap (2026–2027)

> **Scope**: Structured two-phase delivery schedule spanning foundational CLETR research (November 2026) through enterprise 11-language production scaling and continuous autonomous CI benchmarking (through January 31, 2027).

---

## Phase 1: Core Research Foundation (Nov 14 – Nov 24, 2026) ✅

| Day | Date | Milestone Focus | Key Deliverables |
|---|---|---|---|
| **Day 01** | `2026-11-14` | **Foundational Architecture** | Typed schemas (`core/types.py`), config, Indic normalizer, `lang_id`, CLI (`cli.py`), regression harness (`milestones/day01_foundation.md`). |
| **Day 02** | `2026-11-15` | **Dataset Curation** | Parallel 6-language benchmark, hard distractors, claim-level labels (`data/processed/`, `milestones/day02_dataset_curation.md`). |
| **Day 03** | `2026-11-16` | **Multilingual Retrieval** | BM25, Dense retriever, Reciprocal Rank Fusion (`k=60`), reranking (`milestones/day03_retrieval.md`). |
| **Day 04** | `2026-11-17` | **Generation & Probes** | Standard vs. evidence-constrained prompting `[Doc-X]`, counterfactual number/entity perturbations (`milestones/day04_generation.md`). |
| **Day 05** | `2026-11-18` | **Atomic Claim Verification** | Multilingual clause splitter, negation-aware Cross-Lingual NLI verifier (`milestones/day05_claim_verification.md`). |
| **Day 06** | `2026-11-19` | **Cross-Lingual Consistency** | Pairwise bidirectional entailment, entity drift tracking, intra- vs. cross-family parity (`milestones/day06_consistency.md`). |
| **Day 07** | `2026-11-20` | **CLETR Reliability Scoring** | Multi-signal scoring, logistic calibration, ECE & Brier evaluation (`milestones/day07_reliability.md`). |
| **Day 08** | `2026-11-21` | **Selective Abstention** | 3-tier `ANSWER/WARN/ABSTAIN` policy, native-script refusals, risk-coverage curves (`milestones/day08_abstention.md`). |
| **Day 09** | `2026-11-22` | **Pipeline Integration** | End-to-end `BhashaSentryPipeline` orchestration & stage attribution A–F (`milestones/day09_pipeline_integration.md`). |
| **Day 10** | `2026-11-23` | **Empirical Benchmarking** | Tables 1–5 across RQ1–RQ6, bootstrap significance ($p < 0.001$), qualitative traces (`milestones/day10_experiments.md`). |
| **Day 11** | `2026-11-24` | **Paper & Packaging** | LaTeX manuscript (`docs/paper/main.tex`), reproducible evaluation scripts, Apache 2.0 release. |

---

## Phase 2: Enterprise Scale-Up & Autonomous Continuous Verification (Nov 25, 2026 – Jan 31, 2027) 🚀

| Workstream | Components Shipped | Engineering Impact |
|---|---|---|
| **11-Language Expansion** | Extended `SupportedLanguage` & `LANGUAGE_METADATA` to `kn`, `ml`, `gu`, `or`, `pa`. | Full coverage across Dravidian (`te, ta, kn, ml`) and Indo-Aryan (`hi, bn, mr, gu, or, pa`) families. |
| **Deep Indic NLP** | `IndicNumeralStandardizer` (9 scripts), `AgglutinativeMorphologyEngine`, `SubwordFertilityProfiler`. | Neutralizes script numeral drift and Dravidian case-suffix fragmentation. |
| **Next-Gen Retrieval** | `ColBERTLateInteraction` (MaxSim), `IndicHyDEGenerator`, `MaximalMarginalRelevance`. | Fine-grained token matching and anti-redundancy passage diversification. |
| **Graph & Conformal Guarantees** | `ClaimDependencyGraph` (DAG fallacy propagation), `ConformalRiskController`, `AdaptiveThresholdManager`, `ShapleyPipelineAttribution`. | Finite-sample bounded error ($\mathbb{E}[\text{Risk}] \le \alpha$) and exact stage attributions. |
| **Serving & Cloud Automation** | FastAPI microservice (`server/api.py`), Streamlit UI (`app.py`), Docker Compose, `.github/workflows/autonomous_streak_runner.yml`. | Production REST + interactive cockpit with continuous cloud telemetry commits through Jan 31, 2027. |
