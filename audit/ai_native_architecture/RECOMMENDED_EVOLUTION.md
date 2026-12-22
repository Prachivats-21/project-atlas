# Recommended Evolution — Project Atlas

> **Purpose:** Show how to evolve the current documentation into a genuinely **AI-native operating environment** (Approach C) **without throwing away existing work**, and how **Atlas Intelligence** and **Atlas OS** can progress in parallel as **one architectural project**.
> **Status:** Recommendation only — no existing docs or ADRs have been modified.

---

## 1. What to Keep (Already Strong — Do Not Throw Away)

Almost all of the structural discipline already created in Project Atlas transfers cleanly to Approach C:

- **Five-layer separation** (`Experience` → `Intelligence` → `System Interface` → `OS` → `Hardware`)
- **All 14 active reusable skills** under `.agents/skills/` and the learning-vs-implementation taxonomy in `.agents/skills/README.md`
- **Provider-independent, local-first model routing** (`ADR 0003`) — Ollama + optional Magpie, no assumed paid access
- **Layered memory model** (`ADR 0002`) — episodic/semantic/procedural, provenance, contradiction handling, deletion propagation
- **Controlled autonomy & approval rules** (`ADR 0006`) — Plan → Authorize → Execute → Verify, single-use bound expiring approvals, fail-closed reauthorization
- **External tool vs. host-system operation separation** (`docs/architecture.md`, `ADR 0005`)
- **Replaceable communication adapters** (`ADR 0007`) and **deferred voice architecture** (`ADR 0008`)
- **Learning-first OS gating policy** (`ADR 0004`) — no OS implementation before understanding the concepts
- **Minimal public presentation** (`README.md`) and lightweight Git hygiene (`CONTRIBUTING.md`, PR template)

Nothing here needs to be discarded. What needs to change is the **framing, contract bidirectionality, failure model, and security anchoring**.

---

## 2. Targeted Refinements to Make (When Approved)

Do these **small, high-leverage doc updates** before starting implementation:

| Document | Targeted Refinement |
|---|---|
| `docs/architecture.md` | Reframe Project Atlas as **one AI-native operating environment** (Approach C) developed incrementally on macOS first — replace *"two independent tracks that integrate gradually"*. Add the **Hard Non-LLM Criticality Invariant**, **Degraded-Mode Contract** (unavailable/restarting/overloaded/indeterminate), and **Bidirectional System Interface** diagram (commands down, events/pressure/health up). |
| `ADR 0004` | Resolve the internal contradiction: align the body with **native AI service co-design** rather than "two independent tracks", while keeping the **learning-first OS gate** and leaving kernel choice open. |
| `ADR 0005` | Upgrade the System Interface from a one-way adapter boundary to a **bidirectional OS-service contract** (commands + typed minimized events + resource-pressure signals + health/supervision hooks). Anchor platform adapters as *implementations* of the shared Atlas contract (macOS adapter = host emulation/bridge; Atlas OS adapter = native binding). |
| `ADR 0006` | Add explicit **OS Security Principal & Audit Ownership**: Intelligence runs as an unprivileged principal; authoritative policy and append-only audit live **outside** Intelligence's write authority. |
| `ADR 0002` | Clarify the **event ingestion & privacy boundary** between `system-services/system-events/` and `intelligence/memory/` (opt-in domains, minimization/redaction before persistence, no raw telemetry firehose). |
| `ADR 0003` | Note that `intelligence/models/` consumes **OS resource-pressure / backpressure signals** (RAM, thermal, power) to shed background work or route to lighter models before starving user apps. |
| `docs/roadmap.md` | Reframe the 3 tracks from *separate-then-integrate* to **co-evolving around a shared contract**: (1) **Shared Architecture & Contracts**, (2) **Atlas Intelligence on macOS Adapter**, (3) **Atlas OS Learning & Native Realization**. |

*(Note: No new ADRs are required to start, though once approved you may optionally add one dedicated ADR for **Degraded Mode, Supervision & Resource Governance**.)*

---

## 3. How Both Tracks Proceed in Parallel as ONE Project

The secret is a **shared contract core** that both tracks treat as authoritative:

```mermaid
flowchart LR
    Contract["Shared AI-Native Contract\n(System Interface v0, Security Principal,\nEvent Model, Resource Pressure, Degraded Mode)"]
    Int["Atlas Intelligence Track\n(builds & tests against Contract\nusing macOS + Mock Adapters)"]
    OS["Atlas OS Learning Track\n(studies how real OSes implement\nthe exact primitives Contract assumes)"]

    Contract --> Int
    Contract --> OS
    OS -. "feeds sharper constraints\nback into Contract" .-> Contract
    Int -. "validates real workloads\nagainst Contract" .-> Contract
```

### Practical Parallel Workflow
1. **Contract-first (lightweight, living docs):**
   - Keep `system-services/` contracts platform-neutral, small, and versioned.
   - Include **mock/fake adapters** in `tests/` so contract assumptions are verified without macOS-specific hacks.
2. **Atlas Intelligence (active build on macOS):**
   - Runs as a **restricted, supervised service** on macOS via the **macOS Platform Adapter**.
   - Never imports macOS/Linux APIs inside `intelligence/`.
   - Exercises real degraded-mode behavior (kill Intelligence, trigger fake resource-pressure signals, verify deterministic UI/fallback and fail-closed approvals).
   - Uses Discord as the first replaceable adapter (`ADR 0007`), **without** baking chat-turn assumptions into core status, task, or approval contracts.
3. **Atlas OS (learning-first track):**
   - Instead of abstract textbook reading detached from Project Atlas, tie each learning stage directly to a **real Project Atlas contract question**:
     - *Computer architecture / memory:* How do hardware/OS memory limits isolate a local LLM worker from user apps?
     - *Systems programming / ABI:* How should unprivileged services talk over typed IPC without crashing each other?
     - *OS fundamentals / processes / scheduling:* How does a supervisor restart a failed AI service with backoff and enforce hard CPU/RAM quotas?
     - *Security / capabilities:* How do OS capabilities prevent a prompt-injected agent from bypassing authorization or altering audit logs?
     - *Filesystems / networking / drivers:* How should OS events, storage provenance, and network egress rules be enforced deterministically?
4. **No premature kernel decision:**
   - Every contract decision above applies equally whether **Atlas OS** eventually uses a custom minimal kernel (for deep learning) or a hardened existing kernel base (for daily usability). Defer that choice until the OS fundamentals stage is complete.

---

## 4. Recommended Decision Sequence Before Writing Code

1. **Review and approve** (or revise) this `audit/ai_native_architecture/` review.
2. **Update** `docs/architecture.md`, `docs/roadmap.md`, and the targeted revision notes in ADRs `0002`–`0006` (keeping unapproved ADRs as **Proposed** until you explicitly accept them).
3. **Decide** whether to add a single **Proposed** ADR for **Degraded Mode, Supervision & Resource Governance**.
4. **Only then** begin Milestone 1 (starting with runtime foundations + minimal bidirectional System Interface contract + mock adapter tests on macOS).
