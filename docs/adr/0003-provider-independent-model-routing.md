# ADR 0003: Provider-Independent Model Routing

- **Status:** Proposed
- **Date:** 2026-12-19

## Context

Hard-coding a single hosted provider creates vendor lock-in and assumes paid API access. Project Atlas should run using local or free configured models while keeping optional gateway/hosted providers swappable.

## Decision

Design a provider-independent model routing layer with:

- A minimal common request/response contract and explicit capability flags (tools, structured output, streaming, vision, embeddings).
- A versioned capability registry tracking model IDs, verified limits, local/remote status, latency, and benchmark metadata.
- First-class support for **Ollama** (local inference) and **Magpie** (optional configured gateway/routing layer).
- Hard-constraint filtering (privacy, modality, tools, context) before cost/latency ranking.
- Deterministic fallback limited to eligible transient failures without crossing data-trust boundaries silently.

## Consequences

- Project Atlas can operate with zero paid model access where capable local or free models exist.
- Adds registry and benchmarking maintenance overhead.
- Revisit once representative tasks, local hardware specs, and available providers are benchmarked.

## Revision (2026-12-23): Approach C Resource Governance & Backpressure

Aligned with **Approach C** (original status preserved as **Proposed**):

- Model routing remains inside **Atlas Intelligence** (`intelligence/models/`) and stays free of direct host OS APIs so the same routing contracts operate on macOS today and future Atlas OS.
- **Resource-governance integration:** `intelligence/models/` must consume upstream **resource-pressure signals** (`normal`, `constrained`, `critical`) emitted through the System Interface (memory, CPU, accelerator, thermal, power). Under pressure, routing sheds optional/background work, degrades to lighter permitted local/free models, or fails fast rather than starving interactive user applications.
- Local inference emits optional **advisory resource hints**, while the OS / System Interface retains hard quotas and preemption authority.
