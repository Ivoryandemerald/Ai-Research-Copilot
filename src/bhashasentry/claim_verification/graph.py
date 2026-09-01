from typing import List, Dict, Any, Set
from bhashasentry.core.types import AtomicClaim, ClaimVerificationResult, ClaimVerdict

class ClaimDependencyGraph:
    """
    Constructs a Directed Acyclic Graph (DAG) over atomic claims.
    If a foundational premise claim is REFUTED, all child claims depending
    on it are automatically invalidated to prevent cascading hallucinations.
    """
    
    def __init__(self):
        self.adj: Dict[str, List[str]] = {}
        self.claims: Dict[str, AtomicClaim] = {}
        
    def build_graph(self, claims: List[AtomicClaim]) -> None:
        self.claims = {c.id: c for c in claims}
        self.adj = {c.id: [] for c in claims}
        
        # Link sequential dependency
        for i in range(len(claims) - 1):
            parent = claims[i].id
            child = claims[i+1].id
            self.adj[parent].append(child)
            
    def propagate_invalidation(self, verifications: List[ClaimVerificationResult]) -> List[ClaimVerificationResult]:
        refuted_ids: Set[str] = {v.claim_id for v in verifications if v.verdict == ClaimVerdict.REFUTED}
        invalidated_descendants: Set[str] = set()
        
        def dfs(node: str):
            for child in self.adj.get(node, []):
                invalidated_descendants.add(child)
                dfs(child)
                
        for ref_id in refuted_ids:
            dfs(ref_id)
            
        updated = []
        for v in verifications:
            if v.claim_id in invalidated_descendants and v.verdict == ClaimVerdict.SUPPORTED:
                # Demote supported child to UNGROUNDED due to parent fallacy
                v_copy = v.model_copy()
                v_copy.verdict = ClaimVerdict.UNGROUNDED
                v_copy.neutral_score = 0.90
                v_copy.entailment_score = 0.05
                updated.append(v_copy)
            else:
                updated.append(v)
                
        return updated
