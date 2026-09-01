from enum import Enum
from typing import Dict, List, Any
from pydantic import BaseModel, Field

class SupportedLanguage(str, Enum):
    EN = "en"  # English
    HI = "hi"  # Hindi
    TE = "te"  # Telugu
    TA = "ta"  # Tamil
    BN = "bn"  # Bengali
    MR = "mr"  # Marathi
    KN = "kn"  # Kannada
    ML = "ml"  # Malayalam
    GU = "gu"  # Gujarati
    OR = "or"  # Odia
    PA = "pa"  # Punjabi

class LanguageFamily(str, Enum):
    GERMANIC = "germanic"
    INDO_ARYAN = "indo_aryan"
    DRAVIDIAN = "dravidian"

LANGUAGE_METADATA: Dict[SupportedLanguage, Dict[str, Any]] = {
    SupportedLanguage.EN: {
        "name": "English",
        "script": "Latin",
        "family": LanguageFamily.GERMANIC,
        "unicode_range": (0x0020, 0x007F),
        "resource_level": "high",
        "default_tau_answer": 0.70,
        "default_tau_warn": 0.40,
    },
    SupportedLanguage.HI: {
        "name": "Hindi",
        "script": "Devanagari",
        "family": LanguageFamily.INDO_ARYAN,
        "unicode_range": (0x0900, 0x097F),
        "resource_level": "medium_high",
        "default_tau_answer": 0.72,
        "default_tau_warn": 0.42,
    },
    SupportedLanguage.TE: {
        "name": "Telugu",
        "script": "Telugu",
        "family": LanguageFamily.DRAVIDIAN,
        "unicode_range": (0x0C00, 0x0C7F),
        "resource_level": "medium",
        "default_tau_answer": 0.74,
        "default_tau_warn": 0.45,
    },
    SupportedLanguage.TA: {
        "name": "Tamil",
        "script": "Tamil",
        "family": LanguageFamily.DRAVIDIAN,
        "unicode_range": (0x0B80, 0x0BFF),
        "resource_level": "medium",
        "default_tau_answer": 0.74,
        "default_tau_warn": 0.45,
    },
    SupportedLanguage.BN: {
        "name": "Bengali",
        "script": "Bengali",
        "family": LanguageFamily.INDO_ARYAN,
        "unicode_range": (0x0980, 0x09FF),
        "resource_level": "medium_high",
        "default_tau_answer": 0.72,
        "default_tau_warn": 0.42,
    },
    SupportedLanguage.MR: {
        "name": "Marathi",
        "script": "Devanagari",
        "family": LanguageFamily.INDO_ARYAN,
        "unicode_range": (0x0900, 0x097F),
        "resource_level": "medium",
        "default_tau_answer": 0.73,
        "default_tau_warn": 0.44,
    },
    SupportedLanguage.KN: {
        "name": "Kannada",
        "script": "Kannada",
        "family": LanguageFamily.DRAVIDIAN,
        "unicode_range": (0x0C80, 0x0CFF),
        "resource_level": "medium",
        "default_tau_answer": 0.75,
        "default_tau_warn": 0.46,
    },
    SupportedLanguage.ML: {
        "name": "Malayalam",
        "script": "Malayalam",
        "family": LanguageFamily.DRAVIDIAN,
        "unicode_range": (0x0D00, 0x0D7F),
        "resource_level": "medium",
        "default_tau_answer": 0.75,
        "default_tau_warn": 0.46,
    },
    SupportedLanguage.GU: {
        "name": "Gujarati",
        "script": "Gujarati",
        "family": LanguageFamily.INDO_ARYAN,
        "unicode_range": (0x0A80, 0x0AFF),
        "resource_level": "medium",
        "default_tau_answer": 0.73,
        "default_tau_warn": 0.43,
    },
    SupportedLanguage.OR: {
        "name": "Odia",
        "script": "Odia",
        "family": LanguageFamily.INDO_ARYAN,
        "unicode_range": (0x0B00, 0x0B7F),
        "resource_level": "low_medium",
        "default_tau_answer": 0.76,
        "default_tau_warn": 0.48,
    },
    SupportedLanguage.PA: {
        "name": "Punjabi",
        "script": "Gurmukhi",
        "family": LanguageFamily.INDO_ARYAN,
        "unicode_range": (0x0A00, 0x0A7F),
        "resource_level": "medium",
        "default_tau_answer": 0.74,
        "default_tau_warn": 0.44,
    },
}

class BhashaSentryConfig(BaseModel):
    # Retrieval Hyperparameters
    bm25_k1: float = 1.5
    bm25_b: float = 0.75
    rrf_k: int = 60
    top_k_retrieval: int = 5
    dense_dim: int = 384
    use_colbert_late_interaction: bool = True
    use_hyde: bool = True
    mmr_diversity: float = 0.3
    
    # Traceability Multi-Signal Weights
    weight_retrieval: float = 0.25
    weight_support: float = 0.45
    weight_contradiction: float = 0.20
    weight_consistency: float = 0.10
    
    # Abstention & Conformal Prediction Thresholds
    tau_answer: float = 0.72
    tau_warn: float = 0.45
    conformal_alpha: float = 0.05  # 95% guaranteed non-hallucination coverage
    enable_adaptive_thresholds: bool = True
    
    # Random Seed
    random_seed: int = 42
