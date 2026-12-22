from job_intelligence import evaluate_vacancy


ratings = {
    "duties_match": 4.5,
    "requirements_match": 4,
    "salary_contract": 3,
    "company_progression": None,  # Not stated in the vacancy: keep it unknown.
}

# Example hard gate: fail if the role is actually a call-centre position.
gates = {
    "not_a_disguised_call_centre_role": "pass",
    "salary_is_gross_or_net_and_fixed_or_variable": "unknown",
}

print(evaluate_vacancy(ratings, gates))
