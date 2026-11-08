# BhashaSentry Dataset Curation & Annotation Methodology

> **Scope**: Cross-lingual corpus architecture, parallel question alignment, controlled distractor design, atomic claim-level factual labels, and programmatic loading via `DatasetLoader` (`src/bhashasentry/data/` and `data/`).

---

## 1. Benchmark Design Principles

Evaluating cross-lingual RAG reliability requires more than isolated question-answer pairs. Standard English-only QA datasets lack:
1. **Parallel cross-script query alignment** across Dravidian and Indo-Aryan language families.
2. **Explicit source-passage provenance** (`is_gold` vs. topically similar hard distractors).
3. **Sub-sentence claim-level annotations** separating partially supported responses from factually corrupted ones.

BhashaSentry structures every evaluation example as a linked trace tuple:
`{Query(language), Supporting Passages, Distractor Passages, Reference Answer, Atomic Claims, Factual Verdicts}`.

---

## 2. Corpus Components & Repository Artifacts

The curated evaluation assets are stored under `data/processed/` and ingested by `DatasetLoader` (`src/bhashasentry/data/dataset_loader.py`):

| Artifact File | Schema / Contents | Purpose |
|---|---|---|
| [`data/processed/bhashasentry_gold_benchmark.json`](../data/processed/bhashasentry_gold_benchmark.json) | Full benchmark items across 6 primary evaluation languages (`120` curated evaluation items in full benchmark stats). | End-to-end retrieval, hallucination detection, and abstention benchmarking (`bhashasentry_v1_eval`). |
| [`data/processed/cross_lingual_queries.json`](../data/processed/cross_lingual_queries.json) | Semantically aligned parallel queries across `en`, `hi`, `te`, `ta`, `bn`, `mr`. | Evaluating retrieval drop (RQ1) and cross-lingual answer contradiction (RQ3). |
| [`data/processed/multilingual_passages.json`](../data/processed/multilingual_passages.json) | `Passage` objects with `id`, `title`, `text`, `language`, `domain`, and `is_gold`. | Indexing the core hybrid retrieval store and FastAPI inference backend. |
| [`data/processed/pilot_dataset.json`](../data/processed/pilot_dataset.json) | High-density pilot subset for rapid annotation calibration and smoke tests. | Early validation of claim splitting and NLI label thresholds. |

---

## 3. Multilingual Coverage & External Resource Alignment

BhashaSentry maps across two typologically distinct Indian language families plus English (`en`):
- **Dravidian Family**: Telugu (`te`), Tamil (`ta`), plus extended NLP/threshold support for Kannada (`kn`) and Malayalam (`ml`).
- **Indo-Aryan Family**: Hindi (`hi`), Bengali (`bn`), Marathi (`mr`), plus extended NLP/threshold support for Gujarati (`gu`), Odia (`or`), and Punjabi (`pa`).

External community benchmarks such as **IndicRAGSuite**, **IndicGenBench**, and **BHRAM-IL** serve as reference schemas and external baselines alongside the independently constructed cross-lingual evidence trace subset managed by `BenchmarkCurator` (`src/bhashasentry/data/benchmark_curator.py`) and `ClaimAnnotator` (`src/bhashasentry/data/claim_annotator.py`).

---

## 4. Controlled Distractor & Claim Annotation Taxonomy

To isolate Problem B (Retrieval) from Problem C (Evidence Utilization) and Problem D (Generation Hallucination), the corpus includes **hard negative distractors**: passages sharing surface keywords and entities with the gold passage (e.g., passages covering *Mangalyaan / Mars Orbiter Mission* or *Chandrayaan-2* paired alongside *Chandrayaan-3*) that introduce plausible yet incorrect dates or figures if selected carelessly.

### Claim-Level Label Distribution
- **`SUPPORTED` (`55%`)**: Directly entailed by at least one retrieved `Passage` with exact entity and temporal parity.
- **`REFUTED` (`25%`)**: Contradicted explicitly by retrieved evidence (e.g., inverted dates, shifted years, negated actions, or swapped organizations).
- **`UNGROUNDED` (`20%`)**: Neither entailed nor explicitly refuted by retrieved passages—critical for testing whether systems properly **warn or abstain** rather than bluffing.

---

## 5. Programmatic Ingestion Example

```python
from bhashasentry.data.dataset_loader import DatasetLoader

loader = DatasetLoader()
passages = loader.load_passages()
queries = loader.load_cross_lingual_queries()
gold_items = loader.load_gold_benchmark()

print(f"Loaded {len(passages)} indexed passages and {len(queries)} parallel queries.")
```
