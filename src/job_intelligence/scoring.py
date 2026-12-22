"""Transparent vacancy scoring with explicit unknowns and eligibility gates."""

from __future__ import annotations

from typing import Mapping, Optional

WEIGHTS = {
    "duties_match": 40,
    "requirements_match": 30,
    "salary_contract": 15,
    "company_progression": 15,
}
VALID_GATE_STATES = {"pass", "fail", "unknown"}


def evaluate_vacancy(
    ratings: Mapping[str, Optional[float]],
    gates: Optional[Mapping[str, str]] = None,
) -> dict:
    """Evaluate a vacancy.

    Ratings use a 0-5 scale. Missing/None ratings are unknown and excluded from
    the normalized score, but reduce evidence coverage. Any failed gate makes
    the result ineligible; unknown gates require review.
    """
    unexpected = set(ratings) - set(WEIGHTS)
    if unexpected:
        raise ValueError(f"Unknown rating dimensions: {sorted(unexpected)}")

    weighted_points = 0.0
    known_weight = 0
    breakdown = {}

    for dimension, weight in WEIGHTS.items():
        value = ratings.get(dimension)
        if value is None:
            breakdown[dimension] = {
                "rating": None,
                "weight": weight,
                "weighted_points": None,
            }
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 5:
            raise ValueError(f"{dimension} must be a number from 0 to 5 or None")
        points = (float(value) / 5) * weight
        weighted_points += points
        known_weight += weight
        breakdown[dimension] = {
            "rating": float(value),
            "weight": weight,
            "weighted_points": round(points, 2),
        }

    gate_states = dict(gates or {})
    invalid = {name: state for name, state in gate_states.items() if state not in VALID_GATE_STATES}
    if invalid:
        raise ValueError(f"Gate states must be one of {sorted(VALID_GATE_STATES)}: {invalid}")

    failed_gates = sorted(name for name, state in gate_states.items() if state == "fail")
    unknown_gates = sorted(name for name, state in gate_states.items() if state == "unknown")
    coverage = round(known_weight / sum(WEIGHTS.values()) * 100, 1)
    score = round(weighted_points / known_weight * 100, 1) if known_weight else None

    if failed_gates:
        decision = "ineligible"
    elif unknown_gates or known_weight == 0:
        decision = "needs_review"
    elif coverage < 70:
        decision = "insufficient_evidence"
    elif score >= 75:
        decision = "strong_match"
    elif score >= 60:
        decision = "possible_match"
    else:
        decision = "weak_match"

    return {
        "score": score,
        "evidence_coverage": coverage,
        "known_weight": known_weight,
        "total_weight": sum(WEIGHTS.values()),
        "decision": decision,
        "failed_gates": failed_gates,
        "unknown_gates": unknown_gates,
        "breakdown": breakdown,
    }
