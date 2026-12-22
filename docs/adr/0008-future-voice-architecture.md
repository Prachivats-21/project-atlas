# ADR 0008: Future Voice Architecture

- **Status:** Proposed *(deferred — not an immediate implementation requirement)*
- **Date:** 2026-12-19

## Context

A voice-first interaction model is part of Project Atlas's long-term vision inside **Atlas Experience** (`experience/voice/`). However, building real-time audio capture, wake detection, speech-to-text (STT), text-to-speech (TTS), and interruption handling before core reasoning, memory, permissions, and text-based adapters are stable would add premature complexity.

## Decision

Record voice architecture as a **future, deferred decision** rather than an immediate implementation requirement:

- Reserve `experience/voice/` as a placeholder inside the **Atlas Experience** layer.
- When revisited, the voice pipeline should plug into the same channel-neutral **Atlas Intelligence** contract as text/Discord adapters (see [ADR 0007](0007-replaceable-communication-interfaces.md)).
- Evaluate local-first STT/TTS options compatible with Apple Silicon and future Linux/Atlas OS targets without assuming paid API access.
- Do not commit to specific STT/TTS engines, audio libraries, or wake-word models yet.
- Do not start voice implementation until core Atlas Intelligence foundations, permissions, and at least one text interface are working.

## Consequences

- Keeps early development focused on core intelligence, safety boundaries, and reliability.
- Avoids premature hardware/audio coupling during Milestone 0 and early Atlas Intelligence phases.
- Revisit when **Deferred Experience Capabilities** in [`docs/roadmap.md`](../roadmap.md) reaches voice readiness.
