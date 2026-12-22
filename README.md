# AI Job Intelligence

An evidence-first assistant for evaluating job opportunities against a candidate's real profile.

## Why this exists

The goal is not to mass-apply. The goal is to identify credible moves into business development, commercial analysis, operations, customer success and project coordination — while avoiding disguised call-centre roles and unsupported CV claims.

## Current MVP

This first version is a transparent scoring engine. It:
- scores four dimensions using the agreed weights: duties (40), requirements (30), salary/contract (15), company/progression (15);
- keeps unknown information unknown instead of treating it as zero;
- reports evidence coverage alongside the score;
- supports explicit eligibility gates that can override a high score;
- never submits applications or contacts recruiters.

## Scoring rules

Each dimension is rated from 0 to 5. A dimension may be `null` when the vacancy does not provide enough evidence. The overall score is normalized over known dimensions only. Evidence coverage is the share of the total weighting that is actually known.

The score is a decision aid, not an automated hiring prediction. Human review is required before applying.

## Run locally

Requires Python 3.10+ and no third-party packages.

```bash
python -m unittest discover -s tests -v
python examples/evaluate_vacancy.py
```

## Project principles

- Evidence before conclusions.
- Unknown is not zero.
- No invented candidate experience or qualifications.
- Salary values must distinguish gross from net and fixed from variable.
- Human approval before any external action.
- Keep personal data and credentials out of commits.

## Roadmap

1. Transparent scoring engine and tests.
2. Vacancy input format and evidence/source tracking.
3. Candidate profile configuration and eligibility gates.
4. Import and deduplication of vacancies.
5. Optional AI-assisted extraction with human verification.
6. Review workflow and exportable decision log.

## Status

Early prototype. Not a production hiring system.
