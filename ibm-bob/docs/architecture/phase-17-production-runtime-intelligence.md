# Phase 17: Production Observability, Runtime Intelligence & Incident Correlation Engine

## Executive Architecture Summary

Phase 17 of IBM BOB implements a production-grade, evidence-driven **Runtime Intelligence & Production Observability Platform**. It answers the core post-deployment question:

> *"What is actually happening after release?"*

### Core Architectural Principle
IBM BOB strictly enforces:
- **"An alert $\neq$ an incident."**
- **"An incident $\neq$ a code defect."**
- **"BOB MUST correlate evidence before making conclusions."**

---

## 1. 20-Stage Runtime Intelligence Pipeline Execution Flow

```
PRODUCTION TELEMETRY (Logs, Metrics, Traces, Events)
       ↓
TELEMETRY INGESTION & SECRET/PII REDACTION
       ↓
SCHEMA NORMALIZATION & FINGERPRINTING
       ↓
SERVICE TOPOLOGY & DEPENDENCY GRAPH
       ↓
RUNTIME-TO-CODE MAPPING (Span → Call Graph → Code Symbol)
       ↓
RELEASE & DEPLOYMENT CORRELATION
       ↓
POST-DEPLOYMENT BASELINE COMPUTATION (5m - 24h Windows)
       ↓
STATISTICAL ANOMALY DETECTION (EWMA / StdDev)
       ↓
ANOMALY FINGERPRINT DEDUPLICATION
       ↓
INCIDENT CLUSTERING & MULTI-SIGNAL CORRELATION
       ↓
ROOT CAUSE HYPOTHESIS SCORING
       ↓
IMPACT & SLO ERROR BUDGET EVALUATION
       ↓
SAFETY-GATED MITIGATION RECOMMENDATION (Canary Rollback)
       ↓
CLAIM-VALIDATED AI INCIDENT ANALYST
```

---

## 2. Core Architectural Components

1. **`TelemetryIngestionEngine`**:
   - Ingests raw telemetry and enforces automatic secret/PII redaction (tokens, authorization headers, passwords, API keys, emails).
   - Generates deduplication fingerprints for high-cardinality control.
2. **`ObservabilityProvider` Abstraction**:
   - Multi-provider abstraction supporting OpenTelemetry, Prometheus, structured logs, generic JSON, and webhooks without vendor lock-in.
3. **`ServiceGraphEngine`**:
   - Constructs interactive runtime service dependency topology and maps runtime trace spans to Phase 4 Call Graphs, Phase 3 Code Symbols, Phase 7 UCKG nodes, and Phase 16 Releases.
4. **`AnomalyDetectionEngine`**:
   - Dynamically computes baseline metrics (P50, P95, P99 latency, error rate, request rate, CPU/memory) across 5m to 24h rolling windows.
   - Evaluates statistical thresholds to detect `ERROR_SPIKE`, `LATENCY_SPIKE`, `RESOURCE_ANOMALY`, `DEPENDENCY_ANOMALY`, and `AVAILABILITY_DROP`.
5. **`IncidentCorrelationEngine`**:
   - Clusters multiple correlated anomalies into unified incidents to prevent alert storms.
   - Evaluates Root Cause Hypotheses (`NEW_RELEASE`, `CODE_CHANGE`, `DEPENDENCY_CHANGE`, `CONFIGURATION_CHANGE`, `INFRASTRUCTURE`, `DATABASE`, `RESOURCE_EXHAUSTION`).
   - Tracks SLO compliance and error budget consumption (`Warn` vs `Block Release`).
   - Integrates with Phase 13 (Defect Engine) and Phase 16 (Release Health).
6. **`IncidentAssistant`**:
   - Conversational AI Incident Analyst backed by Phase 9 claim validation with safety controls preventing un-authorized production actions.

---

## 3. Database Schema

Phase 17 introduces 24 dedicated ORM models in `app/models/runtime_engine.py`:
- `runtime_services`, `runtime_dependencies`, `telemetry_events`, `runtime_logs`, `runtime_metrics`, `runtime_traces`, `runtime_spans`, `runtime_events`, `runtime_baselines`, `anomalies`, `incident_clusters`, `incidents`, `incident_impacts`, `incident_timeline`, `incident_evidence`, `slo_definitions`, `slo_breaches`, `error_budgets`, `performance_regressions`, `security_incidents`, `mitigation_recommendations`, `post_incident_reviews`, `runtime_audit_events`.
