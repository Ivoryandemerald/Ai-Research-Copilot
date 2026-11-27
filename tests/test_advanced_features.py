import unittest
from bhashasentry.config import SupportedLanguage
from bhashasentry.nlp.numerals import IndicNumeralStandardizer
from bhashasentry.nlp.morphology import AgglutinativeMorphologyEngine
from bhashasentry.nlp.fertility import SubwordFertilityProfiler
from bhashasentry.retrieval.colbert import ColBERTLateInteraction
from bhashasentry.retrieval.mmr import MaximalMarginalRelevance
from bhashasentry.claim_verification.entities import FineGrainedEntityGrounder
from bhashasentry.claim_verification.graph import ClaimDependencyGraph
from bhashasentry.reliability.conformal import ConformalRiskController
from bhashasentry.evaluation.shapley import ShapleyPipelineAttribution
from bhashasentry.core.types import Query, Passage, AtomicClaim, ClaimVerificationResult, ClaimVerdict

class TestAdvancedFeatures(unittest.TestCase):
    def test_numeral_standardization(self):
        norm = IndicNumeralStandardizer()
        # Telugu numerals ౨౦౨౩ -> 2023
        self.assertEqual(norm.normalize_numerals("చంద్రయాన్ ౨౦౨౩"), "చంద్రయాన్ 2023")
        # Devanagari numerals २०२३ -> 2023
        self.assertEqual(norm.normalize_numerals("वर्ष २०२३"), "वर्ष 2023")

    def test_morphology_stemming(self):
        engine = AgglutinativeMorphologyEngine()
        stem, sfx = engine.stem_suffix("చంద్రునిపై", SupportedLanguage.TE)
        self.assertEqual(sfx, "పై")
        self.assertEqual(stem, "చంద్రుని")

    def test_subword_fertility(self):
        profiler = SubwordFertilityProfiler()
        res = profiler.estimate_fertility("చంద్రయాన్ విజయవంతంగా దిగింది", SupportedLanguage.TE)
        self.assertGreater(res["fertility_factor"], 2.5)

    def test_colbert_interaction(self):
        colbert = ColBERTLateInteraction()
        q = Query(id="q1", text="Chandrayaan lunar landing", language=SupportedLanguage.EN)
        p = Passage(id="p1", text="Chandrayaan-3 achieved lunar landing successfully.", language=SupportedLanguage.EN)
        score = colbert.maxsim_score(q, p)
        self.assertGreater(score, 0.4)

    def test_entity_grounding(self):
        grounder = FineGrainedEntityGrounder()
        c = AtomicClaim(id="c1", text="Chandrayaan-3 landed on 23 August 2023.", language=SupportedLanguage.EN)
        p = Passage(id="p1", text="Chandrayaan-3 landed on 23 August 2023 near lunar south pole.", language=SupportedLanguage.EN)
        res = grounder.verify_entity_grounding(c, [p])
        self.assertTrue(res["entity_grounding_passed"])

    def test_claim_dependency_graph(self):
        graph = ClaimDependencyGraph()
        c1 = AtomicClaim(id="c1", text="Root premise", language=SupportedLanguage.EN)
        c2 = AtomicClaim(id="c2", text="Dependent claim", language=SupportedLanguage.EN)
        graph.build_graph([c1, c2])
        
        v1 = ClaimVerificationResult(claim_id="c1", claim_text="Root", verdict=ClaimVerdict.REFUTED, entailment_score=0.1, contradiction_score=0.9, neutral_score=0.0)
        v2 = ClaimVerificationResult(claim_id="c2", claim_text="Dep", verdict=ClaimVerdict.SUPPORTED, entailment_score=0.9, contradiction_score=0.0, neutral_score=0.1)
        
        updated = graph.propagate_invalidation([v1, v2])
        # c2 should be invalidated to UNGROUNDED
        self.assertEqual(updated[1].verdict, ClaimVerdict.UNGROUNDED)

    def test_conformal_risk_control(self):
        crc = ConformalRiskController(alpha=0.05)
        scores = [0.95, 0.90, 0.85, 0.80, 0.40, 0.20]
        labels = [1, 1, 1, 1, 0, 0]
        tau = crc.calibrate(scores, labels)
        self.assertGreaterEqual(tau, 0.40)
        pred = crc.predict_with_guarantee(0.92)
        self.assertEqual(pred["action"], "ANSWER")

    def test_shapley_attribution(self):
        shapley = ShapleyPipelineAttribution()
        res = shapley.compute_shapley_values(0.9, 0.8, 0.1, 0.85)
        self.assertIn("relative_percentage", res)
        self.assertGreater(res["relative_percentage"]["support"], 20.0)

if __name__ == "__main__":
    unittest.main()
