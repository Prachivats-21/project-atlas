# ADR 0004: OS Development Strategy

- **Status:** Proposed
- **Date:** 2026-12-19

## Context

Project Atlas aims to combine a persistent AI runtime (**Atlas Intelligence**) with an operating environment developed over time (**Atlas OS**). Attempting to build custom OS internals and an AI runtime simultaneously from scratch creates high cognitive load, stalls usable progress, and risks building OS abstractions on weak fundamentals.

## Decision

Run two independent tracks that integrate gradually:

1. **Atlas Intelligence (active development track):** Build on **macOS** first via the System Interface boundary (see [ADR 0005](0005-system-interface-and-platform-adapters.md)).
2. **Atlas OS (learning-first track):** Follow a structured learning sequence covering computer architecture, systems programming, OS fundamentals, kernel concepts, memory management, process management, filesystems, and drivers/networking.

**Gating rule:** Do not implement `operating-system/` components until the project owner understands the relevant underlying concepts.

The `operating-system/` directories remain structural placeholders until those milestones are reached.

## Consequences

- Keeps Atlas Intelligence usable and verifiable early on macOS without waiting for custom OS progress.
- Ensures OS design decisions are informed by genuine systems understanding rather than copied boilerplate.
- Delays native OS integration by design; requires discipline to avoid premature OS code.
- Revisit once the OS fundamentals learning phase is complete and the owner decides whether Atlas OS will be built from scratch (educational/minimal) or atop an existing kernel base for daily use.

## Revision (2026-12-23): Approach C — Co-Designed AI-Native Environment

Supersedes the earlier "two independent tracks" framing while preserving the **learning-first OS gate** and leaving kernel/language choices open (original status preserved as **Proposed**):

- **Single co-designed architecture:** Project Atlas is **one AI-native operating environment**, not two independent products connected later. Both **Atlas Intelligence** (active build on macOS) and **Atlas OS** (learning-first track) are designed around the same shared, bidirectional System Interface contract ([ADR 0005](0005-system-interface-and-platform-adapters.md)), security principal model ([ADR 0006](0006-controlled-autonomy-and-permissions.md)), resource-governance signals, and degraded-mode semantics.
- **Hard criticality invariant:** No LLM logic enters the kernel; boot, auth, isolation, scheduling, filesystem integrity, permissions, audit, and recovery remain deterministic.
- **Learning-first gate preserved:** Do **not** implement `operating-system/` components until the project owner understands the relevant underlying concepts. Tie OS study directly to the shared contract primitives (isolation, IPC, supervision, quotas, capabilities, events).
- **Host vs. target:** macOS is the initial development host (with documented adapter limits in `docs/architecture.md`), not the final OS.
- **Open decisions preserved:** Kernel strategy (custom minimal kernel vs. existing kernel base) and implementation language remain intentionally open.
