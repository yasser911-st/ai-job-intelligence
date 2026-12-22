"""Evidence-first job opportunity evaluation."""

from .scoring import WEIGHTS, evaluate_vacancy

__all__ = ["WEIGHTS", "evaluate_vacancy"]
