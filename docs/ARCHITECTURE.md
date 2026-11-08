# BhashaSentry Systems Architecture Blueprint

> **Scope**: End-to-end engineering architecture, module topology across 11 subpackages, typed Pydantic data contracts (`src/bhashasentry/core/types.py`), and multi-surface serving stack (Python SDK, FastAPI REST service, Streamlit UI, Docker).

---

## 1. Architectural Philosophy: Auditing the Full RAG Lifecycle

Conventional RAG guardrails evaluate only the **final generated text**. In multilingual settings—particularly when an Indic user queries an English knowledge base—a failure at *any* upstream stage silently cascades downstream:

```text
[User Question (11 Languages)]
        │
        ▼
  1. Indic NLP Layer           ──▶ Failure A: Tokenization, Sandhi & Numeral Drift
        │
        ▼
  2. Hybrid + ColBERT + HyDE   ──▶ Failure B: Cross-Lingual Lexical/Embedding Gap
        │
        ▼
  3. MMR & Context Selection   ──▶ Failure C: Distractor Bleed / Ignored Evidence
        │
        ▼
  4. Constrained Generation    ──▶ Failure D: Invented Dates, Entities & Numbers
        │
        ▼
  5. Claim Extraction & NLI    ──▶ Decomposes & Grounds Claims via Dependency DAG
        │
        ▼
  6. Cross-Lingual Consistency ──▶ Failure E: Contrasting Facts Across Languages
        │
        ▼
  7. CLETR + Conformal Risk    ──▶ Failure F: Miscalibrated Overconfidence
        │
        ▼
[Decision Gate]: ANSWER | WARN | ABSTAIN  +  AuditTrace + Shapley Attribution
```

---

## 2. End-to-End Inference Flow

```mermaid
flowchart TD
    Q["User Query (en, hi, te, ta, bn, mr, kn, ml, gu, or, pa)"] --> LID["IndicLanguageIdentifier & Normalizer"]
    LID --> MORPH["IndicNumeralStandardizer & AgglutinativeMorphologyEngine"]
    MORPH --> HYDE["IndicHyDEGenerator (Cross-Lingual Query Bridge)"]
    HYDE --> RET["HybridRRFRetriever (BM25 + Dense + ColBERT MaxSim)"]
    RET --> MMR["MaximalMarginalRelevance (Diversity Reranking)"]
    MMR --> GEN["EvidenceConstrainedGenerator (Mandatory [Doc-X] Citations)"]
    GEN --> EXT["AtomicClaimExtractor (Clause / SPO Decomposition)"]
    EXT --> NLI["CrossLingualNLIVerifier & FineGrainedEntityGrounder"]
    NLI --> DAG["ClaimDependencyGraph (DAG Fallacy Propagation)"]
    GEN --> CONS["CrossLingualParityEvaluator (Pairwise Mutual Entailment)"]
    RET --> SCORER["TraceabilityReliabilityScorer (CLETR)"]
    DAG --> SCORER
    CONS --> SCORER
    SCORER --> CRC["ConformalRiskController & AdaptiveThresholdManager"]
    CRC --> POL{"SelectiveAbstentionPolicy"}
    POL -->|"R >= tau_answer"| ANS["ANSWER"]
    POL -->|"tau_warn <= R < tau_answer"| WARN["WARN (Localized Caution)"]
    POL -->|"R < tau_warn"| ABS["ABSTAIN (Localized Refusal)"]
```

---

## 3. Core Codebase Topology (`src/bhashasentry/`)

| Package | Responsibility | Key Modules & Classes |
|---|---|---|
| `core/` | Typed domain schemas, structured logging, exceptions, caching | `Query`, `Passage`, `AtomicClaim`, `ClaimVerificationResult`, `ReliabilitySignal`, `AbstentionDecision`, `AuditTrace` (`types.py`), `EvidenceAuditLogger` (`logger.py`) |
| `nlp/` | Script detection, numeral normalization, morphology, fertility | `IndicLanguageIdentifier` (`lang_id.py`), `IndicNormalizer` (`normalizer.py`), `IndicNumeralStandardizer` (`numerals.py`), `AgglutinativeMorphologyEngine` (`morphology.py`), `SubwordFertilityProfiler` (`fertility.py`), `IndicTokenizer` (`tokenizer.py`) |
| `retrieval/` | Hybrid sparse-dense retrieval, ColBERT, HyDE, MMR, distractors | `BM25Retriever` (`bm25.py`), `DenseRetriever` (`dense.py`), `HybridRRFRetriever` (`hybrid.py`), `ColBERTLateInteraction` (`colbert.py`), `IndicHyDEGenerator` (`hyde.py`), `MaximalMarginalRelevance` (`mmr.py`), `DistractorMiner` (`distractor_miner.py`), `Reranker` (`reranker.py`) |
| `generation/` | Standard vs. evidence-constrained generation & counterfactual probes | `StandardRAGGenerator` (`standard_rag.py`), `EvidenceConstrainedGenerator` (`constrained.py`), `PromptTemplates` (`prompt_templates.py`), `NumberEntityPerturber` (`perturbations.py`), `DistractorSimulator` (`distractor_simulator.py`) |
| `claim_verification/` | Proposition splitting, entity alignment, NLI, Claim DAG | `AtomicClaimExtractor` (`claim_extractor.py`), `CrossLingualNLIVerifier` (`nli_verifier.py`), `FineGrainedEntityGrounder` (`entities.py`), `ClaimDependencyGraph` (`graph.py`), `ContradictionDetector` (`contradiction_detector.py`), `IndicSplitters` (`indic_splitters.py`) |
| `consistency/` | Cross-lingual agreement, entity drift, family asymmetry | `CrossLingualParityEvaluator` (`cross_lingual_parity.py`), `AgreementMatrix` (`agreement_matrix.py`), `BidirectionalEntailment` (`bidirectional_entailment.py`), `EntityDrift` (`entity_drift.py`), `FamilyAnalysis` (`family_analysis.py`) |
| `reliability/` | CLETR scoring, calibration, conformal risk, adaptive thresholds | `TraceabilityReliabilityScorer` (`scorer.py`), `ConformalRiskController` (`conformal.py`), `AdaptiveThresholdManager` (`adaptive_thresholds.py`), `CalibrationEngine` (`calibration.py`), `ECECalculator` (`ece.py`), `LearnedScorer` (`learned_scorer.py`) |
| `abstention/` | Selective 3-tier decision policy, refusal generation, risk curves | `SelectiveAbstentionPolicy` (`policy.py`), `MultilingualRefusalEngine` (`refusal_generator.py`), `RiskCoverageAnalyzer` (`risk_coverage.py`), `ThresholdOptimizer` (`threshold_optimizer.py`), `TriggerAttribution` (`trigger_attribution.py`) |
| `evaluation/` | Batch evaluation, stage attribution (A–F), Shapley values | `ShapleyPipelineAttribution` (`shapley.py`), `StageAttribution` (`stage_attribution.py`), `ErrorCascade` (`error_cascade.py`), `BatchEvaluator` (`batch_eval.py`), `ReportGenerator` (`report_generator.py`) |
| `data/` | Benchmark loading, curation, and claim-level annotations | `DatasetLoader` (`dataset_loader.py`), `BenchmarkCurator` (`benchmark_curator.py`), `ClaimAnnotator` (`claim_annotator.py`) |
| `server/` | Production REST API microservice | FastAPI `app` (`api.py`) serving `/health`, `/api/v1/languages`, `/api/v1/query` |
| Root Apps & CLI | Interactive UI cockpit, CLI runner, containerization | `app.py` (Streamlit), `src/bhashasentry/cli.py`, `scripts/web_server.py`, `Dockerfile`, `docker-compose.yml` |

---

## 4. Typed Audit Trace Contract (`core/types.py`)

Every invocation of `BhashaSentryPipeline.process_query(query_text, query_lang)` returns a fully inspectable Pydantic `AuditTrace` object and appends it via `EvidenceAuditLogger`:

```python
AuditTrace(
    trace_id="trace_...",
    timestamp="...",
    query=Query(id=..., text=..., language=SupportedLanguage.TE),
    retrieved_passages=[Passage(...)],
    generated_answer="...",
    claims=[AtomicClaim(...)],
    claim_verifications=[
        ClaimVerificationResult(
            claim_id=...,
            claim_text=...,
            verdict=ClaimVerdict.SUPPORTED | REFUTED | UNGROUNDED,
            entailment_score=...,
            contradiction_score=...,
            neutral_score=...,
            supporting_passage_ids=[...],
        )
    ],
    consistency_results=[CrossLingualConsistencyResult(...)],
    reliability_signal=ReliabilitySignal(
        retrieval_relevance=...,
        claim_support_ratio=...,
        contradiction_penalty=...,
        cross_lingual_consistency=...,
        uncertainty_dispersion=...,
        composite_reliability_score=...,
        calibrated_probability=...,
    ),
    decision=AbstentionDecision(
        verdict=DecisionVerdict.ANSWER | WARN | ABSTAIN,
        confidence=...,
        risk_score=...,
        explanation=...,
        localized_message=...,
    ),
    stage_error_attributed=Optional[str],
)
```

---

## 5. Configuration Surface (`BhashaSentryConfig`)

All retrieval, fusion, conformal, and abstention defaults live in `src/bhashasentry/config.py`:

- **Retrieval**: `bm25_k1 = 1.5`, `bm25_b = 0.75`, `rrf_k = 60`, `top_k_retrieval = 5`, `dense_dim = 384`, `use_colbert_late_interaction = True`, `use_hyde = True`, `mmr_diversity = 0.3`.
- **CLETR Signal Weights**: `weight_retrieval = 0.25`, `weight_support = 0.45`, `weight_contradiction = 0.20`, `weight_consistency = 0.10`.
- **Calibration & Abstention**: `tau_answer = 0.72`, `tau_warn = 0.45`, `conformal_alpha = 0.05`, `enable_adaptive_thresholds = True`, `random_seed = 42`.

---

## 6. Research Questions & Objectives Traceability Matrix

| Objective / RQ | Target Focus | Primary Engineering Module | Key Finding |
|---|---|---|---|
| **O1** | Multilingual query understanding | `nlp/` (`lang_id`, `numerals`, `morphology`) | Case-suffix stripping & numeral normalization eliminate Dravidian lexical fragmentation. |
| **O2 / RQ1** | Cross-lingual retrieval asymmetry | `retrieval/` (`bm25`, `dense`, `hybrid`, `colbert`, `hyde`) | Hybrid RRF elevates Dravidian MRR from `0.525` (BM25 Telugu) to `0.845` (`0.867` macro avg). |
| **O3 / RQ2** | Evidence-grounded generation | `generation/constrained.py`, `claim_verification/` | Citation-constrained generation + atomic claim checks cut ungrounded claims from `24.5%` to `4.2%`. |
| **O4 / RQ4** | Multi-signal hallucination detection | `reliability/scorer.py`, `claim_verification/graph.py` | CLETR achieves `0.912` AUROC and `0.884` AUPRC vs `0.714` softmax entropy. |
| **O5 / RQ3** | Cross-lingual consistency | `consistency/` (`agreement_matrix`, `entity_drift`) | Intra-family agreement (`hi-mr` `0.942`) outpaces cross-family pairs (`en-ta` `0.808`). |
| **O6 / RQ5** | Conformal selective abstention | `abstention/policy.py`, `reliability/conformal.py` | Calibrated selective prediction reaches `0.048` ECE and `0.0%` risk at `70%` coverage. |
| **RQ6** | Stage-level error propagation | `evaluation/shapley.py`, `stage_attribution.py` | Retrieval (`28.4%`) and Generation (`26.8%`) drive over `55%` of end-to-end errors. |
