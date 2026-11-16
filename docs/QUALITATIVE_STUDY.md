# Qualitative Error Traces & Case Studies in Indic Multilingual RAG

> **Scope**: End-to-end forensic trace walkthroughs illustrating how silent cross-lingual hallucinations occur in standard RAG and how BhashaSentry intercepts them (`experiments/qualitative_case_studies.py`).

---

## Case Study 1: Temporal Date Inversion in Telugu (`te`) — Problem D1

- **User Query (`te`)**: `"చంద్రయాన్-3 చంద్రునిపై ఎప్పుడు దిగింది?"` *(When did Chandrayaan-3 land on the Moon?)*
- **Retrieved English Evidence (`[Doc-1]`)**: Contains two distinct chronological events: launch date (`14 July 2023`) and lunar south pole soft-landing date (`23 August 2023`).
- **Standard Unconstrained RAG Output**:
  `"చంద్రయాన్-3 14 జూలై 2023న చంద్రునిపై దిగింది."` *(Synthesizes the launch date as the landing date, emitted with high uncalibrated softmax confidence.)*
- **Root Failure Stage**: **Problem D (Hallucinated Generation)** coupled with **Problem C (Evidence Utilization)** — cross-lingual attention binds `"దిగింది"` *(landed)* to the earlier prominent date token (`14 July 2023`).
- **BhashaSentry CLETR Audit Trace**:
  1. `IndicNumeralStandardizer` & `AgglutinativeMorphologyEngine` isolate `2023` from `2023న` (case suffix `-న`).
  2. `AtomicClaimExtractor` isolates proposition `"చంద్రయాన్-3 14 జూలై 2023న చంద్రునిపై దిగింది"`.
  3. `CrossLingualNLIVerifier` + `FineGrainedEntityGrounder` flag temporal contradiction against landing event -> Claim verdict: `ClaimVerdict.REFUTED` ($S_{\text{contra}}$ penalty triggers).
  4. `SelectiveAbstentionPolicy` outputs localized Telugu **`ABSTAIN`** refusal instead of propagating misinformation.

---

## Case Study 2: Entity & Mission Swap Under Distractor Context in Tamil (`ta`) — Problem C1

- **User Query (`ta`)**: `"சந்திரயான்-3 திட்டத்தை செயல்படுத்திய அமைப்பு எது?"` *(Which organization executed the Chandrayaan-3 mission?)*
- **Retrieved Context Bundle**: Passage #1 covers *ISRO Chandrayaan-3* (`is_gold=True`); Passage #2 covers *NASA Artemis* (`is_gold=False` hard distractor).
- **Standard Unconstrained RAG Output**: Blends context passages and attributes the milestone incorrectly, failing factual grounding.
- **BhashaSentry CLETR Intervention**:
  1. `MaximalMarginalRelevance` + `HybridRRFRetriever` rank `[Doc-1]` first; `EvidenceConstrainedGenerator` mandates inline attribution `[Doc-1]`.
  2. `FineGrainedEntityGrounder` verifies uppercase acronyms (`ISRO`) and Tamil organization string (`இஸ்ரோ`) directly against `[Doc-1]`.
  3. Unsupported external organizations (`NASA`) are flagged (`entity_grounding_passed = False`), suppressing entity drift.

---

## Case Study 3: Cascading Fallacy Propagation in Hindi (`hi`) — Claim Dependency DAG

- **Generated Compound Answer (`hi`)**: Contains two sequential assertions:
  - *Premise (`claim_001`)*: `"चंद्रयान-3 2019 में लॉन्च किया गया था।"` *(Launched in 2019 — factually **REFUTED**)*
  - *Conclusion (`claim_002`)*: `"इसने मिशन को सफलतापूर्वक पूरा किया।"` *(Completed the mission successfully — superficially generic/entailed in isolation)*
- **Why Standard NLI Fails**: Evaluating each sentence independently gives `50%` support (`1/2`), artificially inflating reliability.
- **BhashaSentry `ClaimDependencyGraph` Fix**:
  Since `claim_001` is marked `REFUTED`, DFS invalidation propagates down edge `claim_001 -> claim_002`, demoting `claim_002` from `SUPPORTED` to `UNGROUNDED` (`neutral_score = 0.90`, `entailment_score = 0.05`). Consequently $S_{\text{sup}}$ drops to `0.0`, forcing `ABSTAIN`.

---

## Case Study 4: Cross-Lingual Parity Divergence Across `en-te` vs `hi-mr` — Problem E

- **Parallel Queries**: Identical question asked in Marathi (`mr`), Hindi (`hi`), and Telugu (`te`).
- **Observed Behavior**: Hindi and Marathi outputs show high agreement (`0.942` agreement rate, `0.980` numerical parity), whereas Telugu diverges in temporal phrasing (`0.815` agreement vs. English).
- **BhashaSentry Resolution**: `CrossLingualParityEvaluator` computes $S_{\text{cons}}$ and lowers Telugu confidence under `AdaptiveThresholdManager` (`tau_answer = 0.74` for Telugu vs `0.70` for English), surfacing a localized **`WARN`** banner whenever cross-lingual parity drops.
