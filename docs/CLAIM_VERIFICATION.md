# Atomic Claim Verification, Entity Grounding & Dependency DAG Protocol (RQ2 & RQ4)

> **Scope**: Fine-grained verification of generated outputs via compound Indic clause splitting, Cross-Lingual NLI, NER/date grounding, and Directed Acyclic Claim Dependency fallacy propagation (`src/bhashasentry/claim_verification/`).

---

## 1. Motivation: Why Paragraph-Level Scoring Masks Hallucinations

A single generated paragraph in Telugu or Hindi frequently mixes **true background facts** with **one hallucinated date or entity** (e.g., correct organization `ISRO`, correct mission `Chandrayaan-3`, wrong landing date `14 July 2023`). Passage-level cosine similarity or full-answer NLI averages over the whole text and wrongly approves the answer.

BhashaSentry solves this through four sequential verification stages:
1. **Atomic Proposition Decomposition** (`AtomicClaimExtractor`)
2. **Cross-Lingual NLI Verification** (`CrossLingualNLIVerifier`)
3. **Fine-Grained Entity & Numeral Grounding** (`FineGrainedEntityGrounder`)
4. **Claim Dependency Graph Fallacy Propagation** (`ClaimDependencyGraph`)

---

## 2. Multi-Script Atomic Proposition Decomposition (`AtomicClaimExtractor`)

Compounds in Indic prose join clauses via script-specific conjunctions. `AtomicClaimExtractor` (`src/bhashasentry/claim_verification/claim_extractor.py`):
1. Segments sentences using `IndicTokenizer.split_sentences` (handling Purna Viram `।`, double Danda `॥`, and Latin punctuation).
2. Strips inline citation tags (`[Doc-...]`).
3. Splits conjoined multi-proposition sentences (`len(words) > 6`) across multilingual conjunction markers: `" and "`, `" మరియు "`, `" तथा "`, `" மற்றும் "`, `" এবং "`, `" आणि "`, `", "`.
4. Filters fragments shorter than 3 tokens and emits typed `AtomicClaim` records (`claim_001`, `claim_002`, ...).

---

## 3. Cross-Lingual NLI Decision Boundaries (`CrossLingualNLIVerifier`)

Each extracted `AtomicClaim` is normalized (`IndicNormalizer`) and evaluated against every retrieved `Passage` $\in \mathcal{E}$ using negation-aware premise-hypothesis matching (`not`, `కాదు`, `नहीं`, `இல்லை`, `নয়`, `नाही`).

Let $p_{\text{entail}}$ and $p_{\text{contra}}$ denote the highest premise entailment and contradiction probabilities across $\mathcal{E}$, with residual neutral mass $p_{\text{neutral}} = \max(0, 1 - (p_{\text{entail}} + p_{\text{contra}}))$. Verdict classification follows strict decision rules:

$$
\text{Verdict}(c, \mathcal{E}) =
\begin{cases}
\text{ClaimVerdict.REFUTED} & \text{if } p_{\text{contra}} > 0.60 \\[4pt]
\text{ClaimVerdict.SUPPORTED} & \text{else if } p_{\text{entail}} \ge 0.55 \\[4pt]
\text{ClaimVerdict.UNGROUNDED} & \text{otherwise}
\end{cases}
$$

---

## 4. Fine-Grained Named Entity & Date Grounding (`FineGrainedEntityGrounder`)

Even slight numerical changes rarely flip coarse semantic embeddings. `FineGrainedEntityGrounder` (`src/bhashasentry/claim_verification/entities.py`) explicitly isolates and cross-checks critical factual anchors between each claim and the concatenated passage context:

- **Temporal Dates**: Matches full day-month-year expressions (supporting English months alongside Telugu/Devanagari month strings like `ఆగస్టు`, `జూలై`, `अगस्त`, `जुलाई`) and standalone 4-digit years.
- **Physical Quantities & Units**: Extracts numerical figures and units (`km`, `kg`, `meters`, `మీటర్లు`, `मीटर`, `కోట్లు`, `crore`, `lakh`).
- **Organizations & Acronyms**: Matches uppercase English acronyms and Indic institutional names (`ఇస్రో`, `इसरो`, `இஸ்ரோ`, `ইসরো`).

Any extracted date or organization absent from `full_context` flags `entity_grounding_passed = False` and exposes exact `unsupported_dates` and `unsupported_organizations` diagnostics.

---

## 5. Claim Dependency DAG & Cascading Fallacy Propagation (`ClaimDependencyGraph`)

Complex answers form inferential chains where a derived conclusion relies on an earlier factual premise. `ClaimDependencyGraph` (`src/bhashasentry/claim_verification/graph.py`):

1. Constructs a Directed Acyclic Graph $G = (\mathcal{C}, E)$ over sequential claims (`claim_001 -> claim_002 -> ...`).
2. Identifies all root/intermediate nodes verified as `ClaimVerdict.REFUTED`.
3. Executes Depth-First Search (`dfs`) from every refuted node to mark all reachable downstream descendant claims.
4. **Demotes Supported Descendants**: Any child claim initially marked `ClaimVerdict.SUPPORTED` that logically builds upon a refuted ancestor is downgraded to `ClaimVerdict.UNGROUNDED` (`neutral_score = 0.90`, `entailment_score = 0.05`), preventing cascading hallucinations from inflating $S_{\text{sup}}$.

```mermaid
flowchart LR
    C1["Claim 1: Launched 14 July 2019 (REFUTED)"] --> C2["Claim 2: Orbit reached Aug 2019 (SUPPORTED -> DEMOTED to UNGROUNDED)"]
    C2 --> C3["Claim 3: Landed near South Pole (SUPPORTED -> DEMOTED to UNGROUNDED)"]
```
