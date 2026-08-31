# Phase 9: AI Code Reasoning Engine (ACRE) Architecture

## Overview
Phase 9 implements **ACRE (AI Code Reasoning Engine)** as a strictly downstream natural language reasoning layer. It translates natural language developer questions into evidence-grounded responses without ever hallucinating software entities, call paths, or logic defects.

## Core Pipelines

```
Natural Language Query
       │
       ▼
Query Understanding Engine ──► Intent Classification & Scope Extraction
       │
       ▼
Entity Resolver ────────────► Disambiguate Identifiers (Symbol/File/Finding)
       │
       ▼
Graph-RAG Retriever ────────► Multi-Hop UCKG, Call Graph, CFG & Data-Flow Subgraph
       │
       ▼
Secret Redactor ────────────► Redact Sensitive API Keys/Tokens ([REDACTED_SECRET])
       │
       ▼
LLM Model Provider ─────────► Generation (MockDeterministicProvider / External API)
       │
       ▼
Claim Validator ────────────► Ground Atomic Claims against Static Facts (Zero Hallucination)
       │
       ▼
Reasoning Result & Trace ───► Response + Citations + Verified Claims
```

## Key Modules

- `app/models/ai_reasoning.py`: ORM models for reasoning sessions, requests, responses, atomic claims, evidence, traces, audits, model usage, prompt versions, and response caches.
- `app/analysis/ai/query_understanding.py`: Natural language intent classifier (13 modes).
- `app/analysis/ai/entity_resolver.py`: DB symbol/file resolver with ambiguity protection.
- `app/analysis/ai/evidence_bundle.py`: Data structure and SHA256 provenance fingerprint generator.
- `app/analysis/ai/retriever.py`: Multi-hop Graph-RAG retriever.
- `app/analysis/ai/providers/secret_redactor.py`: Regex secret masking engine.
- `app/analysis/ai/providers/base_provider.py`: Abstract `LLMProvider` interface.
- `app/analysis/ai/providers/mock_provider.py`: Zero-cost offline deterministic provider.
- `app/analysis/ai/providers/external_providers.py`: OpenAI, Anthropic, Gemini, Ollama adapters.
- `app/analysis/ai/claim_validator.py`: Atomic claim extractor and static evidence cross-validator.
- `app/analysis/ai/engine.py`: Master `AICodeReasoningEngine` orchestrator.
- `app/repositories/ai_repository.py`: Async persistence repository.
- `app/api/v1/ai.py`: FastAPI router endpoints (`/api/v1/ai/reason`, `/explain`, `/trace`, `/impact`, `/investigate`, `/architecture`, `/compare`).
- `apps/web/app/(shell)/scans/[scanId]/AIAnalystPanel.tsx`: Next.js 14 interactive reasoning workspace.
