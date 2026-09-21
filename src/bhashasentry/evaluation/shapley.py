from typing import Dict, Any

class ShapleyPipelineAttribution:
    """
    Computes Shapley values quantifying the marginal contribution of each
    RAG pipeline stage to the final reliability score.
    Stages: Retrieval, Claim Entailment, Contradiction Shield, Cross-Lingual Parity.
    """
    
    def compute_shapley_values(
        self,
        retrieval_relevance: float,
        claim_support_ratio: float,
        contradiction_penalty: float,
        consistency_score: float
    ) -> Dict[str, float]:
        # Linear Shapley values under additive CLETR formulation
        phi_retrieval = 0.25 * retrieval_relevance
        phi_support = 0.45 * claim_support_ratio
        phi_contradiction = -0.20 * contradiction_penalty
        phi_consistency = 0.10 * consistency_score
        
        total = abs(phi_retrieval) + abs(phi_support) + abs(phi_contradiction) + abs(phi_consistency)
        
        return {
            "retrieval_importance": round(phi_retrieval, 4),
            "support_importance": round(phi_support, 4),
            "contradiction_importance": round(phi_contradiction, 4),
            "consistency_importance": round(phi_consistency, 4),
            "relative_percentage": {
                "retrieval": round((abs(phi_retrieval) / max(1e-6, total)) * 100, 1),
                "support": round((abs(phi_support) / max(1e-6, total)) * 100, 1),
                "contradiction": round((abs(phi_contradiction) / max(1e-6, total)) * 100, 1),
                "consistency": round((abs(phi_consistency) / max(1e-6, total)) * 100, 1)
            }
        }
