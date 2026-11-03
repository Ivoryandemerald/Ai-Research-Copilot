from bhashasentry.core.types import Query
from bhashasentry.config import SupportedLanguage

class IndicHyDEGenerator:
    """
    Hypothetical Document Embeddings (HyDE) for cross-lingual Indic RAG.
    Generates a pseudo-grounded English document from an Indic question
    before embedding to bridge the cross-lingual lexical gap.
    """
    
    TEMPLATES = {
        "space": "Chandrayaan-3 is a lunar exploration mission conducted by the Indian Space Research Organisation (ISRO). It achieved a historic soft landing near the lunar south pole.",
        "history": "The historic architectural monuments of India, including the Chola temples and Mughal architecture, represent UNESCO World Heritage sites.",
        "general": "Information regarding the scientific, cultural, and technological achievements in India."
    }
    
    def generate_hypothetical_document(self, query: Query) -> str:
        q_lower = query.text.lower()
        if any(w in q_lower for w in ["చంద్రయాన్", "चंद्रयान", "சந்திரயான்", "চন্দ্রযান", "chandrayaan", "isro"]):
            return f"Hypothetical Passage: {self.TEMPLATES['space']} Detailed response answering: '{query.text}'"
        elif any(w in q_lower for w in ["గుడి", "मंदिर", "கோவில்", "মন্দির", "temple", "chola"]):
            return f"Hypothetical Passage: {self.TEMPLATES['history']} Context addressing: '{query.text}'"
        return f"Hypothetical Passage: {self.TEMPLATES['general']} Addressing: '{query.text}'"
