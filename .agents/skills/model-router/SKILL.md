---
name: model-router
description: Design provider-independent model selection, capability registries, benchmarking, fallback, and cost-aware routing across hosted and local models including Magpie and Ollama. Use when an application must select among model providers; model-specific prompt engineering belongs elsewhere.
---
# Model Router

Route requests based on verified capabilities, policy, quality, latency, reliability, privacy, and measured cost. Do not assume paid access or any provider's API shape.

## Architecture
Define a provider abstraction with a small common request/response contract (messages, supported options, usage, finish reason, errors, and cancellation). Preserve provider-specific extensions behind explicit capabilities; do not falsely imply every backend supports tools, structured output, streaming, vision, or embeddings.
Maintain a versioned capability registry with provider/model ID, modality, context/output limits when verified, supported features, local/remote status, availability, license/use constraints, latency and benchmark metadata, and verification timestamp. Treat limits as sourced metadata, not guesses.

## Workflow
1. Inventory use cases, data classification, latency/quality targets, available local hardware, provider policy, and budget. Include a no-paid-access path.
2. Inspect installed Magpie configuration and documented interfaces. Discover configured providers/models through supported listing/configuration mechanisms; do not assume a model or route exists.
3. Register Ollama models from the local Ollama instance and verify model presence, runtime, context/options, and hardware fit. Keep provider IDs explicit.
4. Benchmark representative tasks with fixed prompts, data, sampling settings, and scoring. Track quality, latency percentiles, failures, token/compute use, and reproducibility.
5. Build routing rules: hard constraints first (privacy, modality, tools, context), then quality/latency/cost preferences. Provide deterministic fallback order and circuit-breaker behavior.
6. Log model/provider/version, route reason, timing, safe usage metrics, and outcome without logging sensitive prompts by default. Re-evaluate drift and provider changes.

## Magpie and Ollama
Magpie is an optional routing/provider layer: use only its configured, documented routes and model identifiers. A missing route/model is a configuration/availability issue; do not invent Magpie commands or IDs. Confirm the local Magpie docs and live configured model listing in the target environment.
Ollama is a local provider option. Use its official API and model library documentation for exact endpoints and feature support. Local inference avoids sending prompts to a hosted provider but still requires access control, machine security, license review, and operational monitoring. Do not assume a local model is free of hardware, power, or maintenance cost.

## Decision rules
- Enforce privacy and capability constraints before optimizing cost or latency.
- Use a capable available local/free model when it meets quality needs; offer paid providers only as optional configured choices.
- Estimate cost from current provider pricing and actual usage; model prices and limits change. Include local compute in comparisons where relevant.
- Fallback only on eligible transient failures; do not silently route sensitive data to a different trust domain.
- Set request timeouts, concurrency bounds, and retry limits. Avoid duplicate non-idempotent tool execution on retries.
- Keep capability metadata and benchmark claims sourced and dated.

## Failure cases and debugging
For unavailable models verify provider configuration, exact model ID, service health, and local model installation. For unsupported options compare registry entries with provider response. For poor routing inspect constraints, benchmark representativeness, scoring and fallback order. For high latency inspect queueing, cold start, context size, concurrency, and network. For unexpected cost verify usage accounting and routing logs. For Ollama failures check local service readiness, model resources, and compatible request options without assuming hosted features.

## Quality checks and deliverables
Deliver provider interface, capability registry schema, routing policy, fallback matrix, benchmark method/results, cost assumptions, privacy controls, and operational diagnostics. Verify unconfigured providers are not selected, capability claims are evidence-based, no-paid path exists, and fallback preserves data policy.

## References
- Magpie documentation: https://github.com/NousResearch/magpie
- Ollama API: https://github.com/ollama/ollama/blob/main/docs/api.md
- Ollama model library: https://ollama.com/library
- LiteLLM model/provider documentation (alternative abstraction): https://docs.litellm.ai/docs/
- OpenAI API reference (provider-specific example): https://platform.openai.com/docs/api-reference
