# ADR-018: Separation of Predictive Risk from Certainty & Model Governance Architecture

## Status
Accepted

## Context
In software quality, predictions are probabilistic forecasts based on historical patterns, change velocity, complexity, call graph centrality, and runtime signals. Treating predictions as deterministic facts leads to false alarms, unnecessary release blockages, and engineering mistrust.

## Decision
1. **Explicit Non-Certainty Principle**: Risk predictions represent recommended investigation paths, not guaranteed failures.
2. **Distinction of Concepts**:
   - Risk $\neq$ Confidence
   - Confidence $\neq$ Probability
   - Probability $\neq$ Certainty
3. **Temporal Validation**: Features must strictly prevent temporal data leakage (future defect observations are excluded during historical feature generation).
4. **Cold-Start Safety**: Return `INSUFFICIENT_HISTORY` for new components rather than fabricating predictions.
5. **Explainability Requirement**: Every prediction must be accompanied by top contributing factor attributions and counterfactual guidance ("What could reduce this risk?").
6. **Model Registry & Drift Governance**: Models must pass validation gates prior to production activation, and model performance metrics (precision, recall, F1) are tracked with automated drift alerts (`MODEL_DRIFT`).

## Consequences
- Prevents release blockages based solely on speculative predictions unless explicitly configured by policy.
- Provides actionable, evidence-grounded priorities to engineering teams.
- Establishes a feedback loop for continuous model calibration.
