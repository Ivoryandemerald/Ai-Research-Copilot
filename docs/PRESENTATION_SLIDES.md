# BhashaSentry Research Presentation Deck (10-Slide Outline)

> **Audience**: Academic Symposium / AI Engineering Architecture Review  
> **Presenter**: Nani Toka

---

### Slide 1 — The Hidden Crisis in Multilingual RAG
- LLMs sound fluent in Indian languages, yet **fluency does not equal factuality**.
- Real-world failure: Telugu query $\rightarrow$ English document retrieved $\rightarrow$ Telugu answer hallucinates the wrong date (`14 July` instead of `23 August`) at high confidence.
- Existing output-only detectors fail to locate *where* in the RAG pipeline truth broke down.

### Slide 2 — Six Pipeline Failure Modes (Problems A–F)
- **A**: Query understanding drift (Indic regional terms & agglutination).
- **B**: Cross-lingual retrieval asymmetry (BM25 collapses on Dravidian scripts).
- **C**: Evidence utilization bleed (distractor passages hijack generation).
- **D**: Generation hallucination (swapped dates, numbers, organizations).
- **E**: Cross-lingual contradictions (different answers for Hindi vs. Telugu).
- **F**: Overconfident calibration (no principled mechanism to say *"I don't know"*).

### Slide 3 — Why Indic Scripts Break Standard NLP Pipelines
- **Subword Fertility**: Dravidian tokens expand `3.10×–3.65×` vs `1.15×` in English, diluting attention.
- **Agglutination**: Case suffixes bind directly to numbers and nouns (e.g., Telugu `2023న`, `హైదరాబాద్‌లో`).
- **Script Numerals**: 9 distinct Indic Unicode numeral systems require canonicalization prior to verification.

### Slide 4 — The BhashaSentry Architecture (11 Languages)
- Covers Dravidian (`te, ta, kn, ml`), Indo-Aryan (`hi, bn, mr, gu, or, pa`), and English (`en`).
- Full pipeline: Indic NLP $\rightarrow$ HyDE + Hybrid RRF + ColBERT MaxSim + MMR $\rightarrow$ Citation-Constrained LLM $\rightarrow$ Atomic Claim DAG + Entity Grounding $\rightarrow$ CLETR + Conformal Risk Control.

### Slide 5 — Hybrid Retrieval + Late Interaction Results (RQ1)
- Sparse BM25 achieves only `0.510` Recall@1 in Tamil and `0.525` in Telugu.
- Hybrid RRF (`k=60`) lifts macro Recall@3 to **`0.916`** and macro MRR to **`0.867`**.

### Slide 6 — Claim Verification & DAG Fallacy Propagation (RQ2)
- `AtomicClaimExtractor` splits multi-clause Indic responses using script-aware conjunctions.
- `FineGrainedEntityGrounder` catches date/organization mismatches missed by semantic cosine scores.
- `ClaimDependencyGraph` cascades refutations down causal chains so child claims cannot inflate support scores.

### Slide 7 — CLETR Multi-Signal Scoring & Hallucination Detection (RQ4)
- Formulates $\mathcal{R}(q, a, \mathcal{E}) = 0.25 S_{\text{ret}} + 0.45 S_{\text{sup}} - 0.20 S_{\text{contra}} + 0.10 S_{\text{cons}}$.
- **Results**: **`0.912` AUROC** and **`0.884` AUPRC** (vs. `0.714` Softmax Entropy and `0.782` SelfCheckGPT; $p < 0.001$).

### Slide 8 — Cross-Lingual Consistency Across Families (RQ3)
- Intra-family agreement is strong (`hi-mr`: `0.942`, `2.0%` contradictions).
- Cross-family agreement drops sharply (`en-ta`: `0.808`, `11.5%` contradictions) without verification.

### Slide 9 — Conformal Risk Control & Selective Abstention (RQ5 & O6)
- Platt-calibrated CLETR achieves **`0.048` ECE** (vs. `0.228` baseline).
- Three-tier gate (`ANSWER / WARN / ABSTAIN`) reaches **`0.0%` factual risk at `70%` coverage** with fluent native refusals.

### Slide 10 — Stage Error Attribution (RQ6) & Production Stack
- Top root causes: **Retrieval (`28.4%`)** and **Generation (`26.8%`)** = **`55.2%`** of all errors.
- Live engineering stack: FastAPI REST service, Streamlit inspection cockpit, Docker Compose, and 34 automated regression tests.
