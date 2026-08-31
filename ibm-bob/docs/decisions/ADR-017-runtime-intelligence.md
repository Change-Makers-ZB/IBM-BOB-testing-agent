# ADR-017: Production Observability, Runtime Intelligence & Incident Correlation Architecture

## Status
ACCEPTED & IMPLEMENTED

## Context
Production monitoring systems frequently emit fragmented alerts without correlating runtime behavior to specific code commits, releases, database migrations, or dependencies. Furthermore, traditional monitoring tools suffer from alert storms, false certainty, and vendor lock-in.

## Decision
We implement **Phase 17: Production Observability, Runtime Intelligence, Anomaly Detection, Incident Correlation, and Post-Deployment Quality Engine** within IBM BOB based on the following principles:

1. **Evidence-Based Correlation over Assumptions**:
   - An alert does NOT equal an incident.
   - An incident does NOT equal a code defect.
   - BOB must correlate multi-signal evidence (temporal, trace, topology, release) before declaring root cause hypotheses.

2. **Vendor-Neutral Telemetry Abstraction**:
   - `ObservabilityProvider` abstracts OpenTelemetry OTLP, Prometheus, structured logs, and webhooks to avoid single-vendor lock-in.

3. **Privacy & Secret Redaction by Default**:
   - Ingested logs and headers pass through regex redaction to strip bearer tokens, API keys, passwords, session IDs, and PII before database storage or AI analysis.

4. **Fingerprint Deduplication**:
   - Anomalies and errors are hash-fingerprinted to cluster related telemetry spikes into single incidents, preventing 1,000+ alert storms.

5. **AI Safety Controls**:
   - The `IncidentAssistant` provides claim-validated investigation summaries but is strictly prohibited from automatically executing destructive production actions or rollbacks without explicit organizational authorization.

## Consequences
- 100% transparent, evidence-backed incident root-cause diagnosis.
- Seamless correlation across Phase 1–16 assets (Code Symbols, Call Graphs, UCKG, Defects, Releases).
- Zero false certainty; full SLO and Error Budget tracking with automated canary rollback recommendations.
