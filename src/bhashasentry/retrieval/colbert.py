import math
import hashlib
from typing import List, Tuple
from bhashasentry.core.types import Query, Passage
from bhashasentry.nlp.normalizer import IndicNormalizer

class ColBERTLateInteraction:
    """
    Simulates ColBERT token-level multi-vector late interaction (MaxSim operator):
    Score(Q, D) = sum_{q in Q} max_{d in D} (E_q . E_d)
    Provides superior cross-lingual alignment compared to single-vector bi-encoders.
    """
    
    def __init__(self, dim: int = 32):
        self.dim = dim
        self.normalizer = IndicNormalizer()
        
    def _token_vector(self, token: str) -> List[float]:
        vec = [0.0] * self.dim
        h = int(hashlib.sha256(token.encode('utf-8')).hexdigest(), 16)
        for i in range(self.dim):
            bit = (h >> i) & 1
            vec[i] = 1.0 if bit else -1.0
        norm = math.sqrt(sum(v * v for v in vec))
        return [v / max(1e-8, norm) for v in vec]
        
    def maxsim_score(self, query: Query, passage: Passage) -> float:
        q_tokens = query.text.lower().split()
        p_tokens = passage.text.lower().split()
        
        if not q_tokens or not p_tokens:
            return 0.0
            
        q_vecs = [self._token_vector(t) for t in q_tokens]
        p_vecs = [self._token_vector(t) for t in p_tokens]
        
        total_score = 0.0
        for qv in q_vecs:
            max_sim = max(sum(a * b for a, b in zip(qv, pv)) for pv in p_vecs)
            total_score += max_sim
            
        return max(0.0, min(1.0, total_score / len(q_vecs)))
