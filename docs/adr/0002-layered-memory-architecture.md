# ADR 0002: Layered Memory Architecture

- **Status:** Proposed
- **Date:** 2026-12-19

## Context

An assistant that only stores raw conversation transcripts accumulates noise, stale facts, and cross-context leakage. Project Atlas needs durable memory that remains auditable, scoped, correctable, and safe from prompt injection.

## Decision

Plan the memory layer around three distinct memory types:

- **Episodic:** time-stamped event/interaction summaries with source provenance.
- **Semantic:** normalized facts, entities, and preferences.
- **Procedural:** versioned workflow rules/preferences that cannot override system safety or authorization.

Target storage and framework candidates:

- **PostgreSQL** for transactional, tenant-scoped relational storage.
- **pgvector** for similarity search paired with deterministic metadata/scope filters.
- **LangGraph memory store** for cross-thread long-term memory (distinct from short-term graph checkpoints).
- **LangMem** for extraction and consolidation workflows where compatible.

Contradictions must preserve competing claims and provenance rather than silently overwriting facts. Deletion must propagate across source rows, vector indexes, and caches.

## Consequences

- Improved recall precision and auditability compared with transcript dumps.
- Requires explicit choices for embedding model, dimensions, retention policy, and evaluation dataset before implementation.
- Revisit when concrete workload volume and latency targets are measured.
