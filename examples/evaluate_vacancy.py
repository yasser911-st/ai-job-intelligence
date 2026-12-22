import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from job_intelligence import evaluate_vacancy


ratings = {
    "duties_match": 4.5,
    "requirements_match": 4,
    "salary_contract": 3,
    "company_progression": None,  # Not stated in the vacancy: keep it unknown.
}

gates = {
    "not_a_disguised_call_centre_role": "pass",
    "salary_is_gross_or_net_and_fixed_or_variable": "unknown",
}

print(evaluate_vacancy(ratings, gates))
