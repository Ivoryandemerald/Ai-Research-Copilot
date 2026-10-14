from typing import Dict, Any, List
from bhashasentry.config import SupportedLanguage, LANGUAGE_METADATA

class SubwordFertilityProfiler:
    """
    Measures subword fertility (tokens per word) across Indic scripts.
    Dravidian languages typically exhibit 2.5x-3.8x fertility compared to English,
    causing cross-lingual context window exhaustion and attention dilution.
    """
    
    ESTIMATED_FERTILITY_FACTORS = {
        SupportedLanguage.EN: 1.15,
        SupportedLanguage.HI: 1.75,
        SupportedLanguage.BN: 1.85,
        SupportedLanguage.MR: 2.10,
        SupportedLanguage.GU: 1.95,
        SupportedLanguage.PA: 1.80,
        SupportedLanguage.OR: 2.25,
        SupportedLanguage.TE: 3.10,
        SupportedLanguage.TA: 3.25,
        SupportedLanguage.KN: 3.15,
        SupportedLanguage.ML: 3.65
    }
    
    def estimate_fertility(self, text: str, lang: SupportedLanguage) -> Dict[str, Any]:
        words = text.split()
        factor = self.ESTIMATED_FERTILITY_FACTORS.get(lang, 2.0)
        estimated_subwords = int(len(words) * factor)
        
        return {
            "language": lang.value,
            "word_count": len(words),
            "fertility_factor": factor,
            "estimated_subword_tokens": estimated_subwords,
            "attention_dilution_risk": "HIGH" if factor >= 3.0 else ("MEDIUM" if factor >= 2.0 else "LOW")
        }
