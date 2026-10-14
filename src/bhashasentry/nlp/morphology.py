import re
from typing import List, Tuple
from bhashasentry.config import SupportedLanguage, LanguageFamily, LANGUAGE_METADATA

class AgglutinativeMorphologyEngine:
    """
    Handles Dravidian (Telugu, Tamil, Kannada, Malayalam) agglutinative case suffixes
    and Indo-Aryan postpositions to prevent vocabulary fragmentation in RAG.
    """
    
    DRAVIDIAN_SUFFIXES = {
        SupportedLanguage.TE: ["లో", "కు", "కి", "తో", "నుండి", "పై", "గా", "వరకు", "న"],
        SupportedLanguage.TA: ["இல்", "க்கு", "உடன்", "இருந்து", "மீது", "ஆக", "வரை", "ஐ"],
        SupportedLanguage.KN: ["ಅಲ್ಲಿ", "ಗೆ", "ಜೊತೆ", "ಇಂದ", "ಮೇಲೆ", "ಆಗಿ", "ವರೆಗೆ", "ನ್ನು"],
        SupportedLanguage.ML: ["ഇൽ", "ക്ക്", "കൂടെ", "നിന്ന്", "മേൽ", "ആയി", "വരെ", "എ"]
    }
    
    def stem_suffix(self, token: str, lang: SupportedLanguage) -> Tuple[str, str]:
        if lang not in self.DRAVIDIAN_SUFFIXES:
            return token, ""
            
        suffixes = sorted(self.DRAVIDIAN_SUFFIXES[lang], key=len, reverse=True)
        for sfx in suffixes:
            if token.endswith(sfx) and len(token) > len(sfx) + 2:
                stem = token[:-len(sfx)]
                return stem, sfx
        return token, ""

    def segment_tokens(self, tokens: List[str], lang: SupportedLanguage) -> List[str]:
        output = []
        for t in tokens:
            stem, sfx = self.stem_suffix(t, lang)
            output.append(stem)
            if sfx:
                output.append(sfx)
        return output
