# Architectural Gaps — Project Atlas

> **Purpose:** Catalog missing architectural concepts, contradictions, decisions, and dependencies in the current repository docs — separating what **must be decided now** (before implementing either Atlas Intelligence or Atlas OS) from what **can safely remain open**.
> **Status:** Read-only gap analysis grounded in `docs/architecture.md`, `docs/roadmap.md`, and `docs/adr/0001`–`0008`.

---

## 1. Existing Contradictions & Structural Gaps Found

| ID | Gap / Contradiction | Where Observed | Why It Matters |
|---|---|---|---|
| **G1** | **Two-track wording contradicts AI-native goal** | `docs/architecture.md`, `ADR 0004`, `docs/roadmap.md` | Saying *"two independent tracks that integrate gradually"* plus a separate *"Track 3: Integration"* pushes the project toward Approach A (disconnected products). |
| **G2** | **"Native AI service integration" is undefined** | `docs/architecture.md`, `ADR 0004` revision | Named as a long-term requirement, with zero definition of what services exist, their IPC shape, supervision model, or failure semantics. |
| **G3** | **One-way System Interface contract** | `ADR 0005` | Describes Intelligence calling down to OS via adapters, but omits OS-to-Intelligence signals (resource pressure, thermal/power state, supervision/shutdown, minimized lifecycle events). |
| **G4** | **No degraded-mode or offline/crash contract** | Missing across all docs | Nothing defines OS or Experience behavior when Atlas Intelligence is unavailable, restarting, crash-looping, overloaded, or undecided. |
| **G5** | **No resource-governance model for local inference** | `ADR 0003`, `docs/architecture.md` | Model routing ignores RAM/GPU/NPU/CPU/thermal budgets and contention with user applications. |
| **G6** | **Security principal & audit ownership unspecified** | `ADR 0006` | Great approval binding/TTL/reauthorization rules, but no OS-level identity separation (unprivileged principal for Intelligence) or statement that the append-only audit store lives **outside** Intelligence's write authority. |
| **G7** | **Event minimization & privacy boundary underspecified** | `ADR 0002` revision, `system-services/system-events/` | Mentions filtering events before memory storage, but defines no consent model, domain allowlist, redaction boundary, or rate limits. |
| **G8** | **Discord-first UX risk** | `ADR 0007` | Discord is a pragmatic initial adapter, but turn-based chat semantics can subtly distort core contracts away from persistent OS presence (status, background tasks, resource warnings, approval prompts, deterministic fallback UI). |
| **G9** | **No contract-testing strategy spanning macOS → Atlas OS** | `docs/roadmap.md` | Without a platform-neutral contract test suite executed against mock adapters and macOS, the System Interface will drift into macOS-shaped assumptions. |
| **G10** | **No explicit "kernel criticality boundary" rule** | `docs/architecture.md` | The constraint *"no LLM in the kernel"* is implied here, not written down as a hard architectural invariant covering boot, auth, storage, scheduling, and recovery. |

---

## 2. Must Decide NOW (Before Implementing Either OS or Intelligence)

These are foundational invariants and contracts. Deferring them guarantees divergence into two disconnected projects.

| Priority | Decision Needed Now | Concrete Deliverable Needed (Later, Once Approved) |
|---|---|---|
| **P0** | **Commit to Approach C conceptually** (AI-native operating environment co-designed around one shared contract, built incrementally on macOS first) | Revise `docs/architecture.md` and `ADR 0004` wording (remove "two independent tracks") |
| **P0** | **Hard Non-LLM Criticality Invariant** | Explicit rule: boot, login/auth, isolation, scheduling, filesystem integrity, permission enforcement, and recovery never depend on LLM output |
| **P0** | **Bidirectional System Interface Contract (v0)** | Extend minimum contract to include: commands (`Plan`→`Authorize`→`Execute`→`Verify`), typed **events** (OS→Intelligence), **resource-pressure signals**, **health/lifecycle hooks**, and **degraded-mode status** |
| **P0** | **Security Principal & Audit Boundary** | Define Intelligence as an unprivileged service principal; define the authoritative policy/approval engine and append-only audit log as **owned outside Intelligence** |
| **P0** | **Degraded-Mode & Recovery Semantics** | Specify exact behavior for: *unavailable*, *restarting*, *overloaded*, and *low-confidence / indeterminate* (fail-closed approvals, no blind replay of non-idempotent actions, deterministic OS remains usable) |
| **P1** | **Event Privacy & Memory Ingestion Boundary** | Opt-in event domains, minimization/redaction before `intelligence/memory/`, explicit separation of transient telemetry vs. durable user memory |
| **P1** | **Resource Governance Contract** | Basic hint/backpressure protocol (`normal` / `constrained` / `critical` + task-shedding expectations) so `intelligence/models/` is designed for OS contention from day one |
| **P1** | **Single-Contract Compatibility Rule** | Contract tests run against fake/mock adapters + macOS adapter so macOS-specific quirks never leak into `intelligence/` |

---

## 3. Can Safely Remain OPEN (Do Not Prematurely Lock In)

These decisions are **not** required to keep Atlas coherent, and locking them in too early would waste effort or violate the learning-first OS policy.

| Open Decision | Why It Can Wait |
|---|---|
| **Build kernel from scratch vs. existing kernel base (e.g., Linux/microkernel)** | Depends on completing the Atlas OS learning track; Approach C works either way as long as the contract/principal/invariant layer is defined now. |
| **Systems language for Atlas OS (C vs. Rust vs. other)** | Depends on the learning track and eventual kernel choice. |
| **Exact IPC transport** (Unix domain sockets, gRPC, Cap'n Proto, custom OS IPC) | Only the logical contract (typed messages, IDs, timeouts, cancellation, errors) needs to be fixed now; transport can be swapped per platform adapter. |
| **Final desktop shell / compositor** (`experience/desktop/`) | Can evolve independently once the core Experience ↔ Intelligence contract exists. |
| **Voice pipeline, STT/TTS, wake word** (`experience/voice/`) | Already correctly deferred in `ADR 0008`. |
| **Final embedding model, vector dimensions, LangMem vs. alternatives** | Already correctly held as **Proposed** in `ADR 0002` pending evaluation data. |
| **Exact approval TTL values & UI polish** | Policy structure (binding, single-use, TTL, fail-closed, reauth) must be locked now; exact durations (e.g., 60s vs. 5m) can be tuned in implementation. |
| **Specific local/free models & benchmark thresholds** | Managed dynamically via the versioned capability registry (`ADR 0003`). |

---

## 4. Key Hidden Dependencies

1. **Permission enforcement depends on a trusted identity boundary.** On macOS, prototypes often run as the user's own UID — meaning a buggy or compromised Intelligence process could bypass its own `permissions/` wrapper unless sandboxed/separated carefully.
2. **Proactive OS behavior depends on structured events.** Without OS/app lifecycle events, developers tend to fall back on fragile screen-scraping or polling hacks, which directly contradicts AI-native design.
3. **Local-first model routing depends on resource signals.** Without RAM/thermal/battery pressure feedback, local inference on Apple Silicon (or future Atlas OS) can starve the desktop and ruin usability.
4. **Learning-first OS progress depends on bounded study scopes.** Without keeping the shared architectural invariants small and concrete, the OS track can stall in indefinite theory instead of informing real contract refinements.
