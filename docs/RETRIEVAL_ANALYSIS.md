# Cross-Lingual Retrieval & Indic Linguistic Normalization Analysis (Problem B & RQ1)

> **Scope**: Diagnosing and resolving cross-lingual retrieval degradation across Dravidian and Indo-Aryan scripts via Indic NLP normalization, HyDE query bridging, Hybrid RRF, ColBERT MaxSim late interaction, and MMR diversification (`src/bhashasentry/nlp/` and `src/bhashasentry/retrieval/`).

---

## 1. Root Causes of Cross-Lingual Retrieval Asymmetry

When a query written in an Indian language (e.g., Telugu or Tamil) is matched against an English knowledge base, standard retrievers fail due to four compounding phenomena:

1. **Zero Lexical Script Overlap**: Sparse BM25 cannot match Telugu script tokens (`చంద్రయాన్-3`) against ASCII tokens (`Chandrayaan-3`) across Unicode blocks.
2. **Agglutinative Morphology & Case Markers**: Dravidian languages append postpositional suffixes directly onto stems and numbers (e.g., Telugu `2023న`, `హైదరాబాద్‌లో`, Tamil `இந்தியாவில்`). Without morphological stemming, exact entity and year tokens shatter.
3. **Cross-Script Numeral Divergence**: Native script digits (Devanagari `२०२३`, Telugu `౨౦౨౩`, Bengali `২০২৩`) fail exact string checks unless canonicalized to ASCII `2023`.
4. **High Subword Fertility (`SubwordFertilityProfiler`)**: Multilingual tokenizers fragment Dravidian words at **3.10×–3.65×** tokens/word compared to **1.15×** for English, diluting pooled bi-encoder vector representations:

| Language | Code | Fertility Factor | Dilution Risk |
|---|---|---|---|
| English | `en` | `1.15` | `LOW` |
| Hindi | `hi` | `1.75` | `LOW` |
| Punjabi | `pa` | `1.80` | `LOW` |
| Bengali | `bn` | `1.85` | `LOW` |
| Gujarati | `gu` | `1.95` | `LOW` |
| Marathi | `mr` | `2.10` | `MEDIUM` |
| Odia | `or` | `2.25` | `MEDIUM` |
| Telugu | `te` | `3.10` | `HIGH` |
| Kannada | `kn` | `3.15` | `HIGH` |
| Tamil | `ta` | `3.25` | `HIGH` |
| Malayalam | `ml` | `3.65` | `HIGH` |

---

## 2. BhashaSentry Five-Stage Retrieval Stack

### Stage 1: Linguistic Sanitization & Morphology (`src/bhashasentry/nlp/`)
- **`IndicNumeralStandardizer`**: Normalizes numerals across 9 Indic scripts (Devanagari, Bengali, Gurmukhi, Gujarati, Odia, Telugu, Kannada, Malayalam, Tamil) to ASCII digits `0–9`.
- **`AgglutinativeMorphologyEngine`**: Strips agglutinative case suffixes across Telugu (`లో`, `కు`, `కి`, `తో`, `నుండి`, `పై`, `గా`, `వరకు`, `న`), Tamil (`இல்`, `க்கு`, ...), Kannada (`ಅಲ್ಲಿ`, `ಗೆ`, ...), and Malayalam (`ഇൽ`, `ക്ക്`, ...) while preserving roots (`len(token) > len(sfx) + 2`).

### Stage 2: Cross-Lingual Query Bridging (`IndicHyDEGenerator`)
Generates a pseudo-grounded English candidate passage from the Indic query before embedding (`retrieval/hyde.py`), projecting non-Latin queries directly into the semantic manifold of English corpora.

### Stage 3: Hybrid Reciprocal Rank Fusion (`HybridRRFRetriever`)
Fuses sparse Okapi BM25 (`k1 = 1.5`, `b = 0.75`) and dense semantic rankings using Reciprocal Rank Fusion with `rrf_k = 60`:

$$
\text{RRF}(d) = \sum_{r \in \{\text{BM25}, \text{Dense}\}} \frac{1}{60 + \text{rank}_r(d)}
$$

### Stage 4: Token-Level Late Interaction (`ColBERTLateInteraction`)
Instead of collapsing an entire sentence into one pooled embedding, ColBERT computes fine-grained token-level maximum similarity across query tokens $Q$ and passage tokens $D$:

$$
\text{Score}_{\text{MaxSim}}(Q, D) = \frac{1}{|Q|} \sum_{q \in Q} \max_{d \in D} \bigl(E_q \cdot E_d\bigr)
$$

### Stage 5: Redundancy Control (`MaximalMarginalRelevance`)
Selects non-redundant, diverse top-$k$ evidence chunks (`lambda_mult = 0.7`, default `mmr_diversity = 0.3` in config) so hard-negative distractors do not crowd out gold context:

$$
\text{MMR}(d) = \lambda \cdot \text{Sim}(d, Q) - (1 - \lambda) \cdot \max_{s \in S} \text{Jaccard}(d, s)
$$

---

## 3. Empirical Retrieval Results (RQ1)

Verbatim metrics from [`experiments/results/table1_retrieval_metrics.csv`](../experiments/results/table1_retrieval_metrics.csv) across 120 parallel benchmark items:

| Language | Family | BM25 R@1 | BM25 R@3 | Dense R@1 | Dense R@3 | Hybrid RRF R@1 | Hybrid RRF R@3 | Hybrid MRR |
|---|---|---|---|---|---|---|---|---|
| **English** | Germanic | `0.850` | `0.925` | `0.875` | `0.950` | **`0.925`** | **`0.975`** | **`0.942`** |
| **Hindi** | Indo-Aryan | `0.675` | `0.785` | `0.750` | `0.865` | **`0.825`** | **`0.915`** | **`0.868`** |
| **Marathi** | Indo-Aryan | `0.650` | `0.765` | `0.740` | `0.860` | **`0.815`** | **`0.910`** | **`0.860`** |
| **Bengali** | Indo-Aryan | `0.625` | `0.740` | `0.735` | `0.855` | **`0.810`** | **`0.905`** | **`0.854`** |
| **Telugu** | Dravidian | `0.525` | `0.650` | `0.725` | `0.840` | **`0.800`** | **`0.900`** | **`0.845`** |
| **Tamil** | Dravidian | `0.510` | `0.635` | `0.710` | `0.835` | **`0.785`** | **`0.890`** | **`0.832`** |
| **Macro Avg** | — | `0.639` | `0.750` | `0.756` | `0.868` | **`0.828`** | **`0.916`** | **`0.867`** |

### Key Conclusions (Answering RQ1)
1. **Dravidian Lexical Penalty**: Sparse BM25 drops from `0.850` Recall@1 (English) to `0.525` (Telugu) and `0.510` (Tamil).
2. **Hybrid Fusion Recovery**: Combining sparse exact entity cues with dense cross-lingual representations via RRF lifts macro Recall@1 by **+18.9 points** (`0.639` → `0.828`) and macro Recall@3 to **`0.916`**, restoring Dravidian MRR to `0.832–0.845`.
