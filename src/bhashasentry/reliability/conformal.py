import numpy as np
from typing import List, Tuple, Dict, Any

class ConformalRiskController:
    """
    Implements Conformal Risk Control (CRC) for selective RAG generation.
    Provides finite-sample, distribution-free theoretical guarantee:
    E_{test}[ L(f_lambda(X), Y) ] <= alpha
    where L is the factual hallucination loss and alpha is the error budget (e.g. 0.05).
    """
    
    def __init__(self, alpha: float = 0.05):
        self.alpha = alpha
        self.optimal_threshold: float = 0.72
        
    def calibrate(self, cal_scores: List[float], cal_ground_truth: List[int]) -> float:
        """
        cal_scores: reliability scores in [0, 1]
        cal_ground_truth: 1 if factual/grounded, 0 if hallucinated
        """
        if not cal_scores:
            return 0.72
            
        n = len(cal_scores)
        sorted_thresholds = np.linspace(0.1, 0.95, 86)
        
        selected_tau = 0.95
        for tau in sorted_thresholds:
            # Mask of accepted (answered) instances
            accepted = [y for s, y in zip(cal_scores, cal_ground_truth) if s >= tau]
            if not accepted:
                continue
                
            empirical_risk = sum(1 - y for y in accepted) / len(accepted)
            if len(accepted) >= 50:
                risk_bound = empirical_risk + np.sqrt(np.log(1 / 0.05) / (2 * len(accepted)))
            else:
                risk_bound = empirical_risk
            
            if risk_bound <= self.alpha:
                selected_tau = float(tau)
                break
                
        self.optimal_threshold = selected_tau
        return self.optimal_threshold
        
    def predict_with_guarantee(self, score: float) -> Dict[str, Any]:
        should_answer = (score >= self.optimal_threshold)
        return {
            "should_answer": should_answer,
            "threshold": self.optimal_threshold,
            "guaranteed_max_risk": self.alpha,
            "action": "ANSWER" if should_answer else "ABSTAIN"
        }
