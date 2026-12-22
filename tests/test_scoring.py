import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from job_intelligence.scoring import evaluate_vacancy


class EvaluateVacancyTests(unittest.TestCase):
    def test_full_evidence_perfect_match(self):
        result = evaluate_vacancy({
            "duties_match": 5,
            "requirements_match": 5,
            "salary_contract": 5,
            "company_progression": 5,
        })
        self.assertEqual(result["score"], 100.0)
        self.assertEqual(result["evidence_coverage"], 100.0)
        self.assertEqual(result["decision"], "strong_match")

    def test_unknown_is_not_zero_and_reduces_coverage(self):
        result = evaluate_vacancy({
            "duties_match": 4,
            "requirements_match": 3,
            "salary_contract": None,
            "company_progression": None,
        })
        # (4/5 * 40 + 3/5 * 30) / 70 * 100 = 71.4
        self.assertEqual(result["score"], 71.4)
        self.assertEqual(result["evidence_coverage"], 70.0)
        self.assertIsNone(result["breakdown"]["salary_contract"]["weighted_points"])

    def test_failed_gate_overrides_high_score(self):
        result = evaluate_vacancy(
            {key: 5 for key in (
                "duties_match", "requirements_match", "salary_contract", "company_progression"
            )},
            {"required_degree": "fail"},
        )
        self.assertEqual(result["score"], 100.0)
        self.assertEqual(result["decision"], "ineligible")

    def test_unknown_gate_requires_review(self):
        result = evaluate_vacancy({"duties_match": 5}, {"work_location": "unknown"})
        self.assertEqual(result["decision"], "needs_review")

    def test_invalid_rating_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_vacancy({"duties_match": 6})

    def test_unknown_dimension_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_vacancy({"culture_fit": 4})


if __name__ == "__main__":
    unittest.main()
