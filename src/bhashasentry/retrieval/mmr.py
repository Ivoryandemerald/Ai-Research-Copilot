from typing import List, Tuple
from bhashasentry.core.types import Passage, Query

class MaximalMarginalRelevance:
    """
    Maximal Marginal Relevance (MMR) for diverse, non-redundant context selection:
    MMR = argmax_{d in C \\ S} [ lambda * Sim(d, Q) - (1 - lambda) * max_{s in S} Sim(d, s) ]
    """
    
    def __init__(self, lambda_mult: float = 0.7):
        self.lambda_mult = lambda_mult
        
    def _jaccard(self, text_a: str, text_b: str) -> float:
        set_a = set(text_a.lower().split())
        set_b = set(text_b.lower().split())
        if not set_a or not set_b:
            return 0.0
        return len(set_a.intersection(set_b)) / len(set_a.union(set_b))
        
    def rerank_diverse(self, candidates: List[Tuple[Passage, float]], top_k: int = 3) -> List[Passage]:
        if not candidates:
            return []
            
        selected: List[Passage] = []
        remaining = [p for p, _ in candidates]
        
        # Pick top relevant first
        first = candidates[0][0]
        selected.append(first)
        remaining.remove(first)
        
        while len(selected) < top_k and remaining:
            best_score = -float('inf')
            best_cand = None
            
            for cand in remaining:
                # Find original score
                rel_score = next((s for p, s in candidates if p.id == cand.id), 0.5)
                # Compute max redundancy with already selected passages
                max_redundancy = max(self._jaccard(cand.text, sel.text) for sel in selected)
                mmr_val = self.lambda_mult * rel_score - (1.0 - self.lambda_mult) * max_redundancy
                
                if mmr_val > best_score:
                    best_score = mmr_val
                    best_cand = cand
                    
            if best_cand:
                selected.append(best_cand)
                remaining.remove(best_cand)
            else:
                break
                
        return selected
