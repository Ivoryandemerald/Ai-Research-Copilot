import sys
from pathlib import Path

# Add src to python path
REPO_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO_ROOT / "src"))

import streamlit as st
import pandas as pd
import json

from bhashasentry.config import SupportedLanguage, LANGUAGE_METADATA, BhashaSentryConfig
from bhashasentry.pipeline import BhashaSentryPipeline
from bhashasentry.data.dataset_loader import DatasetLoader
from bhashasentry.consistency.agreement_matrix import PairwiseConsistencyMatrix
from bhashasentry.nlp.fertility import SubwordFertilityProfiler
from bhashasentry.nlp.numerals import IndicNumeralStandardizer
from bhashasentry.claim_verification.entities import FineGrainedEntityGrounder
from bhashasentry.evaluation.shapley import ShapleyPipelineAttribution
from bhashasentry.reliability.adaptive_thresholds import AdaptiveThresholdManager

st.set_page_config(
    page_title="BhashaSentry Enterprise AI | Multilingual RAG Reliability Platform",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enterprise Modern Styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    .hero-badge {
        display: inline-block;
        padding: 6px 14px;
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(147, 51, 234, 0.1) 100%);
        border: 1px solid rgba(59, 130, 246, 0.3);
        border-radius: 9999px;
        color: #2563eb;
        font-size: 0.82rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        margin-bottom: 12px;
    }
    
    .hero-title {
        font-size: 2.6rem;
        font-weight: 800;
        background: linear-gradient(135deg, #0f172a 0%, #334155 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        line-height: 1.15;
        margin-bottom: 8px;
    }
    
    .hero-sub {
        font-size: 1.1rem;
        color: #64748b;
        margin-bottom: 24px;
        line-height: 1.5;
    }
    
    .metric-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 18px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.04);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.08);
    }
    
    .decision-pill {
        display: inline-block;
        padding: 8px 18px;
        border-radius: 8px;
        font-weight: 700;
        font-size: 0.95rem;
        letter-spacing: 0.02em;
    }
    .pill-ANSWER { background: #dcfce7; color: #15803d; border: 1px solid #86efac; }
    .pill-WARN { background: #fef3c7; color: #b45309; border: 1px solid #fde68a; }
    .pill-ABSTAIN { background: #fee2e2; color: #b91c1c; border: 1px solid #fca5a5; }
    
    .verdict-SUPPORTED { background: #dcfce7; color: #166534; font-weight: 700; padding: 3px 8px; border-radius: 4px; }
    .verdict-REFUTED { background: #fee2e2; color: #991b1b; font-weight: 700; padding: 3px 8px; border-radius: 4px; }
    .verdict-UNGROUNDED { background: #fef3c7; color: #92400e; font-weight: 700; padding: 3px 8px; border-radius: 4px; }
</style>
""", unsafe_allow_html=True)

st.markdown('<span class="hero-badge">Enterprise Research Platform</span>', unsafe_allow_html=True)
st.markdown('<div class="hero-title">BhashaSentry | Multilingual RAG Reliability Engine</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-sub">Autonomous Evidence Traceability, Cross-Lingual Hallucination Elimination, and Conformal Risk Control across 11 Indian Languages.</div>', unsafe_allow_html=True)

# Initialize pipeline in cache
@st.cache_resource
def get_pipeline():
    pipe = BhashaSentryPipeline()
    loader = DatasetLoader()
    passages = loader.load_passages()
    pipe.index_knowledge_base(passages)
    return pipe

pipeline = get_pipeline()
adaptive_mgr = AdaptiveThresholdManager()
fertility_profiler = SubwordFertilityProfiler()
numeral_norm = IndicNumeralStandardizer()
shapley_engine = ShapleyPipelineAttribution()
entity_grounder = FineGrainedEntityGrounder()

# Sidebar controls
st.sidebar.markdown("### 🌐 Language & Input Settings")

lang_choices = {
    "Auto-Detect Language": None,
    "Telugu (తెలుగు) - Dravidian": SupportedLanguage.TE,
    "Tamil (தமிழ்) - Dravidian": SupportedLanguage.TA,
    "Kannada (ಕನ್ನಡ) - Dravidian": SupportedLanguage.KN,
    "Malayalam (മലയാളം) - Dravidian": SupportedLanguage.ML,
    "Hindi (हिन्दी) - Indo-Aryan": SupportedLanguage.HI,
    "Bengali (বাংলা) - Indo-Aryan": SupportedLanguage.BN,
    "Marathi (मराठी) - Indo-Aryan": SupportedLanguage.MR,
    "Gujarati (ગુજરાતી) - Indo-Aryan": SupportedLanguage.GU,
    "Odia (ଓଡ଼ିଆ) - Indo-Aryan": SupportedLanguage.OR,
    "Punjabi (ਪੰਜਾਬੀ) - Indo-Aryan": SupportedLanguage.PA,
    "English (International Benchmark)": SupportedLanguage.EN
}

selected_lang_label = st.sidebar.selectbox("Target Query Language", list(lang_choices.keys()))
selected_lang = lang_choices[selected_lang_label]

st.sidebar.markdown("---")
st.sidebar.markdown("### 💡 Gold Standard Benchmarks")
sample_queries = {
    "Custom Question": "",
    "Telugu: చంద్రయాన్-3 ల్యాండింగ్ ఎప్పుడు?": "చంద్రయాన్-3 చంద్రునిపై ఎప్పుడు దిగింది?",
    "Tamil: பிரகதீஸ்வரர் கோவில் யார் கட்டியது?": "தஞ்சாவூர் பிரகதீஸ்வரர் கோவில் யாரால் கட்டப்பட்டது?",
    "Kannada: ಚಂದ್ರಯಾನ-3 ಯಾವಾಗ ಇಳಿಯಿತು?": "ಚಂದ್ರಯಾನ-3 ಚಂದ್ರನ ಮೇಲೆ ಯಾವಾಗ ಇಳಿಯಿತು?",
    "Malayalam: ചന്ദ്രയാൻ-3 എപ്പോൾ ഇറങ്ങി?": "ചന്ദ്രയാൻ-3 ചന്ദ്രനിൽ എപ്പോഴാണ് ഇറങ്ങിയത്?",
    "Hindi: चंद्रयान-3 कब और कहां उतरा था?": "चंद्रयान-3 चंद्रमा पर कब और कहां उतरा था?",
    "Bengali: চন্দ্রযান-৩ অভিযান": "চন্দ্রযান-৩ চাঁদে কখন অবতরণ করেছিল?",
    "Marathi: चांद्रयान-३ मोहीम": "चांद्रयान-३ चंद्रावर कधी उतरले?",
    "Gujarati: ચંદ્રયાન-૩ ક્યારે ઉતર્યું?": "ચંદ્રયાન-૩ ચંદ્ર પર ક્યારે ઉતર્યું હતું?",
    "Odia: ଚନ୍ଦ୍ରଯାନ-୩ କେବେ ଅବତରଣ କଲା?": "ଚନ୍ଦ୍ରଯାନ-୩ ଚନ୍ଦ୍ରରେ କେବେ ଅବତରଣ କଲା?",
    "Punjabi: ਚੰਦਰਯਾਨ-੩ ਕਦੋਂ ਉਤਰਿਆ?": "ਚੰਦਰਯਾਨ-੩ ਚੰਦ 'ਤੇ ਕਦੋਂ ਉਤਰਿਆ ਸੀ?",
    "English: Chandrayaan-3 Landing": "When did Chandrayaan-3 land on the Moon?"
}

preset_choice = st.sidebar.selectbox("Load Curated Test Query", list(sample_queries.keys()))

st.sidebar.markdown("---")
st.sidebar.markdown("### 🎛️ CLETR Decision Calibration")
use_adaptive = st.sidebar.checkbox("Enable Language-Adaptive Thresholds", value=True)
tau_ans = st.sidebar.slider("τ Answer (Accept Threshold)", 0.50, 0.95, 0.72, 0.01)
tau_warn = st.sidebar.slider("τ Warn (Warning Threshold)", 0.20, 0.70, 0.45, 0.01)

if not use_adaptive:
    pipeline.config.tau_answer = tau_ans
    pipeline.config.tau_warn = tau_warn
    pipeline.abstention_policy.config.tau_answer = tau_ans
    pipeline.abstention_policy.config.tau_warn = tau_warn

# Main Input Section
default_text = sample_queries[preset_choice] if preset_choice != "Custom Question" else ""
user_query = st.text_area("Input Prompt (Multi-Script Indic or English)", value=default_text, height=90, placeholder="e.g. చంద్రయాన్-3 చంద్రునిపై ఎప్పుడు దిగింది?")

col_btn1, col_btn2, col_btn3 = st.columns([1.5, 1.5, 4])
with col_btn1:
    run_btn = st.button("🚀 Run Full Audit", type="primary", use_container_width=True)
with col_btn2:
    bench_btn = st.button("⚡ Run Full Benchmark", use_container_width=True)

if bench_btn:
    from benchmarks.run_full_evaluation import run_full_evaluation
    with st.spinner("Running 11-Language Benchmark Evaluation..."):
        summary = run_full_evaluation()
    st.success(f"Benchmark Complete! Evaluated: {summary['total_evaluated']} queries | Mean Reliability: {summary['mean_composite_reliability']:.3f}")
    st.json(summary)

if run_btn and user_query.strip():
    with st.spinner("Executing 8-Stage BhashaSentry Multilingual Audit..."):
        # Normalize numerals
        normalized_query = numeral_norm.normalize_numerals(user_query)
        
        # Language Identification & Adaptive Thresholding
        if selected_lang:
            eff_lang = selected_lang
        else:
            eff_lang, _ = pipeline.lang_id.identify(normalized_query)
            
        if use_adaptive:
            ad_thresh = adaptive_mgr.get_adaptive_thresholds(eff_lang)
            pipeline.config.tau_answer = ad_thresh["tau_answer"]
            pipeline.config.tau_warn = ad_thresh["tau_warn"]
            pipeline.abstention_policy.config.tau_answer = ad_thresh["tau_answer"]
            pipeline.abstention_policy.config.tau_warn = ad_thresh["tau_warn"]
            
        trace = pipeline.process_query(normalized_query, eff_lang)
        
        # Subword Fertility Analysis
        fertility_info = fertility_profiler.estimate_fertility(normalized_query, eff_lang)
        
        # Shapley Attribution
        shapley_info = shapley_engine.compute_shapley_values(
            trace.reliability_signal.retrieval_relevance,
            trace.reliability_signal.claim_support_ratio,
            trace.reliability_signal.contradiction_penalty,
            trace.reliability_signal.cross_lingual_consistency
        )

    st.markdown("---")
    
    # 1. Primary Verdict Banner
    verdict = trace.decision.verdict.value
    pill_class = f"pill-{verdict}"
    
    st.markdown(f'<div class="decision-pill {pill_class}">Decision Policy: {verdict}</div>', unsafe_allow_html=True)
    st.write(f"**Confidence**: `{trace.decision.confidence:.2%}` | **Empirical Risk**: `{trace.decision.risk_score:.2%}` | **Language**: `{eff_lang.value.upper()} ({LANGUAGE_METADATA.get(eff_lang, {}).get('name', 'Unknown')})`")
    
    if verdict == "ANSWER":
        st.success(f"**Verified Evidence-Grounded Answer**:\\n\\n{trace.generated_answer}")
    elif verdict == "WARN":
        st.warning(f"**Generated Answer with Reliability Caution**:\\n\\n{trace.generated_answer}")
    else:
        st.error(f"**Selective Abstention Triggered (Hallucination Prevention)**:\\n\\n> *\"{trace.decision.localized_message}\"*\\n\\n*(Root Cause: {trace.decision.explanation})*")

    # 2. Key Metrics Row
    st.markdown("### 📈 Real-Time Multi-Signal Telemetry")
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Composite Reliability", f"{trace.reliability_signal.composite_reliability_score:.3f}")
    with col2:
        st.metric("Claim Support Ratio", f"{trace.reliability_signal.claim_support_ratio:.1%}")
    with col3:
        st.metric("Contradiction Penalty", f"{trace.reliability_signal.contradiction_penalty:.1%}")
    with col4:
        st.metric("Calibrated Probability", f"{trace.reliability_signal.calibrated_probability:.1%}")
    with col5:
        st.metric("Subword Fertility", f"{fertility_info['fertility_factor']:.2f}x", help="Fertility factor relative to English.")

    # 3. Tabbed Deep-Dive
    tab_claims, tab_evidence, tab_shapley, tab_matrix, tab_trace = st.tabs([
        "🔬 Atomic Claims & Entity Grounding",
        "📚 Retrieved Passages & ColBERT",
        "⚖️ Shapley Pipeline Attribution",
        "🌐 11x11 Cross-Lingual Parity",
        "📜 Audit Telemetry (JSON)"
    ])
    
    with tab_claims:
        st.markdown("#### Atomic Proposition Decomposition & NLI Verification")
        if trace.claim_verifications:
            claim_data = []
            for cv in trace.claim_verifications:
                claim_data.append({
                    "Claim ID": cv.claim_id,
                    "Proposition": cv.claim_text,
                    "Verdict": cv.verdict.value,
                    "Entailment Score": f"{cv.entailment_score:.3f}",
                    "Contradiction Score": f"{cv.contradiction_score:.3f}",
                    "Citations": ", ".join(cv.supporting_passage_ids) if cv.supporting_passage_ids else "None"
                })
            st.dataframe(pd.DataFrame(claim_data), use_container_width=True)
        else:
            st.info("No atomic claims extracted (Abstention refusal active).")

    with tab_evidence:
        st.markdown("#### Retrieved Knowledge Passages (Hybrid RRF + MMR)")
        for idx, p in enumerate(trace.retrieved_passages):
            with st.expander(f"Passage {idx+1}: [{p.id}] • Language: {p.language.upper()} • Score: {p.score:.4f} • Gold: {p.is_gold}"):
                st.write(p.text)
                st.caption(f"Domain: {p.domain} | Title: {p.title}")

    with tab_shapley:
        st.markdown("#### Shapley Component Attribution (% Contribution to Final Decision)")
        sh_pct = shapley_info["relative_percentage"]
        st.write(f"- **Claim Support**: `{sh_pct['support']}%`")
        st.write(f"- **Retrieval Quality**: `{sh_pct['retrieval']}%`")
        st.write(f"- **Contradiction Penalty**: `{sh_pct['contradiction']}%`")
        st.write(f"- **Cross-Lingual Consistency**: `{sh_pct['consistency']}%`")

    with tab_matrix:
        st.markdown("#### Pairwise Cross-Lingual Consistency Matrix")
        matrix_gen = PairwiseConsistencyMatrix()
        sample_parallel = {
            SupportedLanguage.EN: "Chandrayaan-3 landed on 23 August 2023.",
            SupportedLanguage.HI: "चंद्रयान-3 23 अगस्त 2023 को उतरा।",
            SupportedLanguage.TE: "చంద్రయాన్-3 23 ఆగస్టు 2023న దిగింది.",
            SupportedLanguage.TA: "சந்திரயான்-3 2023 ஆகஸ்ட் 23 அன்று தரையிறங்கியது.",
            SupportedLanguage.BN: "চন্দ্রযান-৩ ২৩ আগস্ট ২০২৩ তারিখে অবতরণ করেছিল।",
            SupportedLanguage.MR: "चांद्रयान-३ २३ ऑगस्ट २०२३ रोजी उतरले."
        }
        matrix = matrix_gen.compute_matrix(sample_parallel)
        df_matrix = pd.DataFrame(matrix, index=["EN", "HI", "TE", "TA", "BN", "MR"], columns=["EN", "HI", "TE", "TA", "BN", "MR"])
        st.dataframe(df_matrix.style.background_gradient(cmap="Blues", vmin=0.5, vmax=1.0), use_container_width=True)

    with tab_trace:
        st.markdown("#### Full Audit Trace Log")
        st.json(trace.model_dump())

st.markdown("---")
st.markdown("<p style='text-align: center; color: #94a3b8; font-size: 0.85rem;'>BhashaSentry International AI Research Initiative | Principal Investigator: Nani Toka | Apache 2.0 Licensed</p>", unsafe_allow_html=True)
