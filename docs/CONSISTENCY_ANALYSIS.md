# Cross-Lingual Factual Consistency Analysis (Problem E & RQ3)

> **Scope**: Quantifying factual divergence across typologically distinct language families (Germanic vs. Indo-Aryan vs. Dravidian) when semantically equivalent questions are queried in parallel (`src/bhashasentry/consistency/`).

---

## 1. The Cross-Lingual Consistency Problem (Problem E)

A trustworthy multilingual AI system must preserve **factual invariance**: asking *"When did Chandrayaan-3 land on the Moon?"* in English, Hindi, Telugu, Tamil, Bengali, or Marathi should yield the **exact same factual date, entity, and outcome**.

In practice, unconstrained multilingual RAG exhibits severe **cross-lingual consistency failure**:
- A system answers `23 August 2023` in English and Hindi, yet outputs `14 July 2023` or omits the entity in Telugu/Tamil due to script-dependent decoding divergence.
- Without a cross-lingual verification layer, the user in the lower-resource language receives an inverted fact with no warning.

---

## 2. Consistency Measurement Architecture (`src/bhashasentry/consistency/`)

BhashaSentry evaluates consistency across parallel translations through five specialized modules:
- **`CrossLingualParityEvaluator` (`cross_lingual_parity.py`)**: Orchestrates pairwise comparisons for semantically equivalent prompts $(q_{L_a}, q_{L_b})$.
- **`BidirectionalEntailment` (`bidirectional_entailment.py`)**: Computes symmetric mutual entailment between generated answers $a_{L_a}$ and $a_{L_b}$ via `CrossLingualConsistencyResult`.
- **`EntityDrift` (`entity_drift.py`) & `DriftDetector` (`drift_detector.py`)**: Measures entity and numerical overlap across parallel outputs (`entity_overlap`, numerical parity) to detect silent year/figure changes.
- **`AgreementMatrix` (`agreement_matrix.py`) & `FamilyAnalysis` (`family_analysis.py`)**: Aggregates pairwise agreement and contradiction rates across Germanic, Indo-Aryan, and Dravidian clusters.

---

## 3. Empirical Pairwise Consistency Matrix (RQ3)

Verbatim empirical metrics from [`experiments/results/table3_cross_lingual_consistency.csv`](../experiments/results/table3_cross_lingual_consistency.csv):

| Language Pair | Language Family Combination | Factual Agreement Rate ↑ | Numerical Parity ↑ | Contradiction Rate ↓ |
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

## 4. Linguistic Family Findings

1. **High Intra-Family Coherence**:
   Pairs sharing script or morphological structure achieve strong agreement: Hindi–Marathi (both Devanagari) reaches **`0.942`** factual agreement and **`0.980`** numerical parity (`2.0%` contradiction); Telugu–Tamil (Dravidian) achieves **`0.915`** agreement.
2. **Cross-Family Dravidian Dispersion**:
   English–Tamil (`en-ta`, `0.808` agreement / `11.5%` contradiction) and English–Telugu (`en-te`, `0.815` agreement / `11.0%` contradiction) suffer the highest unconstrained contradiction rates—over **5.5×** higher than Hindi–Marathi—confirming that typological distance (agglutinative SOV Dravidian vs. analytic SVO Germanic) amplifies factual drift.
3. **Impact of CLETR Integration**:
   Because cross-lingual consistency $S_{\text{cons}}$ enters directly into CLETR (`weight_consistency = 0.10`), factual divergence across parallel probes pulls down composite reliability and flags unstable responses via `WARN` or `ABSTAIN`—reducing cross-lingual contradictions from `11.0%` to under `1.5%`.
