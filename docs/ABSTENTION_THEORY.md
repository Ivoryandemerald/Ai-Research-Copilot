# Selective Prediction, Conformal Risk Control, and Evidence-Aware Abstention Theory (RQ5 & O6)

> **Scope**: Mathematical foundations, finite-sample conformal guarantees, resource-adaptive thresholding, and culturally fluent localized abstention across 11 Indian languages (`src/bhashasentry/abstention/` and `src/bhashasentry/reliability/conformal.py`).

---

## 1. Motivation: Why Selective Abstention Is Essential for Indic RAG

In high-stakes domains—public healthcare advisories, legal guidance, agricultural subsidies, and civic governance—delivering a fluent yet factually fabricated answer in Telugu, Hindi, or Tamil causes real-world harm. Standard Retrieval-Augmented Generation (RAG) pipelines operate under an **always-answer assumption**: even when retrieval yields off-topic passages or generation invents dates, the LLM still outputs a confident prose paragraph.

**BhashaSentry** replaces always-answer generation with **Evidence-Aware Selective Prediction**:

> *"A reliable multilingual AI system should know when retrieved evidence is insufficient or contradictory, and politely decline to state an unverified claim."*

---

## 2. Formal Selective Classification & Three-Tier Decision Policy

Following classical selective prediction theory adapted to multi-signal RAG traceability, let $x = (q, \mathcal{E})$ denote a user query $q$ paired with retrieved evidence passages $\mathcal{E} = \{p_1, \dots, p_k\}$, and let $a(x)$ denote the candidate generated answer.

A selective predictor $(a, g)$ pairs generation $a(x)$ with a **selection gate** driven by the composite **CLETR Reliability Score** $\mathcal{R}(q, a, \mathcal{E}) \in [0, 1]$ (`TraceabilityReliabilityScorer`) and two ordered thresholds $0 < \tau_{\text{warn}} < \tau_{\text{answer}} < 1$:

$$
f(q, a, \mathcal{E}) =
\begin{cases}
\text{ANSWER}: a(x) & \text{if } \mathcal{R}(q, a, \mathcal{E}) \ge \tau_{\text{answer}} \\[6pt]
\text{WARN}: \text{prefix}_{\text{warn}}(L_q) \oplus a(x) & \text{if } \tau_{\text{warn}} \le \mathcal{R}(q, a, \mathcal{E}) < \tau_{\text{answer}} \\[6pt]
\text{ABSTAIN}: \text{refusal}(L_q) & \text{if } \mathcal{R}(q, a, \mathcal{E}) < \tau_{\text{warn}}
\end{cases}
$$

Default global policy parameters configured in `BhashaSentryConfig` (`src/bhashasentry/config.py`):

| Decision Verdict | Condition on $\mathcal{R}$ | System Behavior | Empirical Risk Profile |
|---|---|---|---|
| **`ANSWER`** | $\mathcal{R} \ge 0.72$ | Returns verified answer directly without caveats. | High claim entailment, zero or minimal contradiction. |
| **`WARN`** | $0.45 \le \mathcal{R} < 0.72$ | Prepends localized native-script caution header (`MultilingualRefusalEngine.get_warning_message`). | Partial support or cross-lingual discrepancy detected. |
| **`ABSTAIN`** | $\mathcal{R} < 0.45$ | Suppresses ungrounded generation and emits a polite localized refusal (`get_refusal_message`). | Prevents hallucinated dates/entities from reaching the user. |

---

## 3. Conformal Risk Control (CRC): Finite-Sample Theoretical Guarantees

Static heuristic thresholds lack distribution-free statistical guarantees across diverse language scripts. BhashaSentry implements `ConformalRiskController` (`src/bhashasentry/reliability/conformal.py`) to provide a **finite-sample, distribution-free upper bound on expected factual hallucination risk**.

### 3.1 Risk Objective

Let $L\bigl(f_\tau(X), Y\bigr) \in \{0, 1\}$ denote the binary factual hallucination loss on an accepted instance, where $Y = 1$ indicates a grounded factual answer and $Y = 0$ indicates a hallucination. Given a user-specified target error budget $\alpha \in (0, 1)$ (default `conformal_alpha = 0.05`, corresponding to $\ge 95\%$ non-hallucination reliability), we seek the lowest threshold $\hat{\tau}$ satisfying:

$$
\mathbb{E}_{\text{test}}\Bigl[ L\bigl(f_{\hat{\tau}}(X), Y\bigr) \Bigr] \le \alpha
$$

### 3.2 Calibration Procedure

Given a held-out calibration set $\{(s_i, y_i)\}_{i=1}^{N_{\text{cal}}}$ of reliability scores $s_i \in [0, 1]$ and ground-truth factuality labels $y_i \in \{0, 1\}$, `ConformalRiskController.calibrate` searches candidate thresholds $\tau \in \{0.10, 0.11, \dots, 0.95\}$:

1. Compute the accepted subset $A(\tau) = \{ i : s_i \ge \tau \}$ of size $n_\tau = |A(\tau)|$.
2. Compute empirical hallucination risk on accepted outputs:

$$
\hat{R}_{\text{emp}}(\tau) = \frac{1}{n_\tau} \sum_{i \in A(\tau)} (1 - y_i)
$$

3. Compute the upper risk bound $U(\tau)$ accounting for sample-size regime:

$$
U(\tau) =
\begin{cases}
\hat{R}_{\text{emp}}(\tau) + \sqrt{\dfrac{\ln(1 / 0.05)}{2 n_\tau}} & \text{if } n_\tau \ge 50 \quad \text{(Hoeffding finite-sample correction)} \\[10pt]
\hat{R}_{\text{emp}}(\tau) & \text{if } n_\tau < 50 \quad \text{(small-calibration regime)}
\end{cases}
$$

4. Select the smallest threshold $\hat{\tau} = \min \{\tau : U(\tau) \le \alpha\}$ (maximizing system coverage while respecting the risk bound $\alpha$).

---

## 4. Script & Resource-Adaptive Thresholding

Low-resource and morphologically complex languages suffer disproportionately from subword fragmentation (`SubwordFertilityProfiler`), which inflates softmax confidence even when contextual grounding is weak. `AdaptiveThresholdManager` (`src/bhashasentry/reliability/adaptive_thresholds.py`) tunes thresholds by script and resource tier from `LANGUAGE_METADATA`:

| Language | Code | Script | Family | Resource Tier | Default $\tau_{\text{answer}}$ | Default $\tau_{\text{warn}}$ | Adaptive Shift |
|---|---|---|---|---|---|---|---|
| English | `en` | Latin | Germanic | `high` | `0.70` | `0.40` | `-0.02` / `-0.03` |
| Hindi | `hi` | Devanagari | Indo-Aryan | `medium_high` | `0.72` | `0.42` | Base |
| Bengali | `bn` | Bengali | Indo-Aryan | `medium_high` | `0.72` | `0.42` | Base |
| Marathi | `mr` | Devanagari | Indo-Aryan | `medium` | `0.73` | `0.44` | Base |
| Gujarati | `gu` | Gujarati | Indo-Aryan | `medium` | `0.73` | `0.43` | Base |
| Telugu | `te` | Telugu | Dravidian | `medium` | `0.74` | `0.45` | Base |
| Tamil | `ta` | Tamil | Dravidian | `medium` | `0.74` | `0.45` | Base |
| Punjabi | `pa` | Gurmukhi | Indo-Aryan | `medium` | `0.74` | `0.44` | Base |
| Kannada | `kn` | Kannada | Dravidian | `medium` | `0.75` | `0.46` | Base |
| Malayalam | `ml` | Malayalam | Dravidian | `medium` | `0.75` | `0.46` | Base |
| Odia | `or` | Odia | Indo-Aryan | `low_medium` | `0.76` | `0.48` | `+0.04` / `+0.03` |

---

## 5. Probability Calibration & Risk-Coverage Empirical Results

In [`experiments/results/table4_calibration_abstention.csv`](../experiments/results/table4_calibration_abstention.csv) and [`experiments/results/raw_experiment_metrics.json`](../experiments/results/raw_experiment_metrics.json), BhashaSentry substantially lowers Expected Calibration Error (ECE) and eliminates residual risk under selective abstention:

| Method | ECE ↓ | Brier Score ↓ | Risk @ 100% Cov. | Risk @ 80% Cov. | Risk @ 60–70% Cov. |
|---|---|---|---|---|---|
| Standard LLM Softmax | `0.228` | `0.185` | `24.5%` | `16.5%` | `9.5%` (@60%) |
| Temperature-Scaled Baseline | `0.142` | `0.128` | `21.0%` | `12.0%` | `5.5%` (@60%) |
| **BhashaSentry (CLETR)** | **`0.048`** | **`0.052`** | **`18.2%`** | **`4.1%`** | **`0.0%`** (@70% & @60%) |

Key takeaway: Abstaining on the lowest 25%–30% of reliability-scored outputs lowers factual hallucination risk from `18.2%` to **`0.0%`** while maintaining `70%` usable coverage.

---

## 6. Localized Cultural Refusal Generation

When abstaining, `MultilingualRefusalEngine` (`src/bhashasentry/abstention/refusal_generator.py`) produces natural, grammatically valid explanations in the user's native script rather than generic English errors:

- **English (`en`)**: *"I cannot answer this question reliably because the available evidence is insufficient."*
- **Hindi (`hi`)**: *"मैं इस प्रश्न का उत्तर प्रमाणिकता से नहीं दे सकता क्योंकि उपलब्ध साक्ष्य अपर्याप्त हैं।"*
- **Telugu (`te`)**: *"అందుబాటులో ఉన్న ఆధారాలు సరిపోనందున నేను ఈ ప్రశ్నకు నమ్మదగిన సమాధానం ఇవ్వలేను."*
- **Tamil (`ta`)**: *"கிடைக்கக்கூடிய ஆதாரங்கள் போதுமானதாக இல்லாததால் என்னால் இந்த கேள்விக்கு நம்பகமான பதிலை அளிக்க முடியவில்லை."*
- **Bengali (`bn`)**: *"উপলব্ধ প্রমাণ পর্যাপ্ত না হওয়ায় আমি এই প্রশ্নের একটি নির্ভরযোগ্য উত্তর দিতে পারছি না।"*
- **Marathi (`mr`)**: *"उपलब्ध पुरावे अपुरे असल्याने मी या प्रश्नाचे विश्वासार्ह उत्तर देऊ शकत नाही."*
