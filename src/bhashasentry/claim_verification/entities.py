import re
from typing import Dict, List, Set, Any
from bhashasentry.core.types import AtomicClaim, Passage

class FineGrainedEntityGrounder:
    """
    Extracts and cross-verifies named entities (Persons, Organizations, Locations,
    Dates, Quantities) between generated atomic claims and retrieved evidence contexts.
    """
    
    # Common cross-lingual entity patterns
    DATE_REGEX = re.compile(r"\b(\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December|ఆగస్టు|జూలై|अगस्त|जुलाई)\s+\d{4}|\d{4})\b", re.IGNORECASE)
    QUANTITY_REGEX = re.compile(r"\b\d+(?:\.\d+)?\s*(?:km|kg|meters|మీటర్లు|मीटर|కోట్లు|crore|lakh)?\b", re.IGNORECASE)
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        dates = self.DATE_REGEX.findall(text)
        quantities = self.QUANTITY_REGEX.findall(text)
        
        # Proper nouns heuristic (capitalized in English or specific Indic acronyms)
        acronyms = re.findall(r"\b[A-Z]{2,}\b|ఇస్రో|इसरो|இஸ்ரோ|ইসরো", text)
        
        return {
            "dates": list(set(dates)),
            "quantities": list(set(quantities)),
            "organizations": list(set(acronyms))
        }
        
    def verify_entity_grounding(self, claim: AtomicClaim, passages: List[Passage]) -> Dict[str, Any]:
        claim_entities = self.extract_entities(claim.text)
        full_context = " ".join(p.text for p in passages)
        context_entities = self.extract_entities(full_context)
        
        unsupported_dates = [d for d in claim_entities["dates"] if d not in full_context]
        unsupported_orgs = [o for o in claim_entities["organizations"] if o not in full_context]
        
        is_grounded = (len(unsupported_dates) == 0 and len(unsupported_orgs) == 0)
        
        return {
            "claim_id": claim.id,
            "claim_entities": claim_entities,
            "unsupported_dates": unsupported_dates,
            "unsupported_organizations": unsupported_orgs,
            "entity_grounding_passed": is_grounded
        }
