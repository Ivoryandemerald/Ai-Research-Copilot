from typing import Dict
from bhashasentry.config import SupportedLanguage, LANGUAGE_METADATA

class AdaptiveThresholdManager:
    """
    Computes dynamic confidence thresholds customized to language resource tier
    and subword fertility factor. Dravidian and lower-resource languages require
    stricter thresholds to offset model overconfidence on fragmented tokens.
    """
    
    def get_adaptive_thresholds(self, lang: SupportedLanguage) -> Dict[str, float]:
        meta = LANGUAGE_METADATA.get(lang, {})
        base_ans = meta.get("default_tau_answer", 0.72)
        base_warn = meta.get("default_tau_warn", 0.45)
        
        resource_level = meta.get("resource_level", "medium")
        if resource_level == "low_medium":
            base_ans += 0.04
            base_warn += 0.03
        elif resource_level == "high":
            base_ans -= 0.02
            base_warn -= 0.03
            
        return {
            "tau_answer": round(base_ans, 3),
            "tau_warn": round(base_warn, 3),
            "language": lang.value
        }
