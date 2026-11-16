# Generation Failure Taxonomy & Adversarial Perturbations (Problems C, D & RQ2)

> **Scope**: Fine-grained taxonomy of context-selection and generation hallucinations in Multilingual Indic RAG, mitigation via citation-constrained prompting, and counterfactual stress-testing (`src/bhashasentry/generation/`).

---

## 1. The Generation Reliability Gap (Problems C & D)

Retrieving the right English passage is necessary but insufficient for factual accuracy. When synthesizing an Indic response from multilingual context, LLM generators introduce two distinct classes of downstream error identified in [`experiments/results/table5_error_propagation_rq6.csv`](../experiments/results/table5_error_propagation_rq6.csv):

- **Problem C — Evidence Utilization Failure (`19.6%` of total pipeline errors)**: The gold document is inside the top-$k$ retrieved passages, yet the model ignores it or blends details from distractors.
- **Problem D — Hallucinated Generation (`26.8%` of total pipeline errors)**: The model invents unsupported dates, quantities, entities, or causal relationships absent from all retrieved text.

Together, utilization and generation errors account for **`46.4%`** of all end-to-end multilingual RAG failures.

---

## 2. Five-Category Failure Taxonomy

| Code | Failure Category | Pipeline Stage | Concrete Cross-Lingual Example | Mitigation Mechanism |
|---|---|---|---|---|
| **C1** | **Distractor Susceptibility** | Context Selection | Context contains both `Chandrayaan-3` (2023) and `Mangalyaan` (2013); generator pulls launch date from distractor passage. | `MaximalMarginalRelevance` diversity ranking + `DistractorMiner` filtering. |
| **C2** | **Lost-in-the-Middle Dilution** | Context Attention | Gold fact sits in Passage #2 between two lengthy passages; high Dravidian token fertility exhausts attention budget. | Contextual sentence compression + citation-anchored ordering. |
| **D1** | **Numerical & Date Hallucination** | Answer Synthesis | Changing `23 August 2023` to `14 July 2023` (swapping launch & landing dates) or drifting to `2019`. | `IndicNumeralStandardizer` + `FineGrainedEntityGrounder` date auditing. |
| **D2** | **Entity & Attribution Fabrication** | Answer Synthesis | Attributing an ISRO lunar mission to NASA or Roscosmos when cross-lingual entity tokens fracture. | Exact acronym/organization grounding check against context passages. |
| **D3** | **Cross-Lingual Inversion** | Translation Synthesis | Generating fluent Telugu/Tamil syntax that flips causal direction, polarity, or negation relative to the English source. | `CrossLingualNLIVerifier` negation check + `CrossLingualParityEvaluator`. |

---

## 3. Standard RAG vs. Evidence-Constrained Generation

BhashaSentry pairs two generator baselines (`src/bhashasentry/generation/`):
1. **`StandardRAGGenerator` (`standard_rag.py`)**: Unconstrained generation baseline susceptible to distractor bleed and ungrounded parametric memory fallback (`24.5%` ungrounded claim rate).
2. **`EvidenceConstrainedGenerator` (`constrained.py`)**: Uses `MultilingualPromptEngine` (`prompt_templates.py`) to mandate explicit passage attribution tags `[Doc-<id>]` and emit an explicit `"EVIDENCE_INSUFFICIENT"` sentinel when `context_passages` is empty rather than hallucinating from parametric weights.

Empirical finding (answering **RQ2**): Enforcing citation-anchored prompting paired with atomic verification lowers ungrounded claim generation from **`24.5%`** down to **`4.2%`**.

---

## 4. Counterfactual Hallucination Stress Testing

To validate detector sensitivity rigorously rather than relying solely on benign samples, `NumberEntityPerturber` (`src/bhashasentry/generation/perturbations.py`) and `DistractorSimulator` (`distractor_simulator.py`) inject controlled adversarial corruptions:
- **Date Shifts**: Perturbing gold years (`2023` → `2021` or `2019`) inside fluent Indic responses.
- **Negation Flips**: Injecting Indic negation tokens (`కాదు`, `नहीं`, `இல்லை`, `নয়`, `नाही`) into otherwise word-overlapping sentences.
- **Cross-Entity Distractor Bleed**: Blending facts from topically adjacent domain entities (e.g., *Chandrayaan-2* vs. *Chandrayaan-3*) to test whether CLETR flags entity mismatch even when retrieval relevance $S_{\text{ret}}$ remains high.
