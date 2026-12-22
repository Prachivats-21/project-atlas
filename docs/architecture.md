# Architecture Notes

> **Status:** Foundation architecture revision (Approach C approved) — no Python or OS implementation exists yet.

## Project Direction: Approach C (AI-Native Operating Environment)

Project Atlas is **one co-designed AI-native operating environment**, not two independent projects connected later.

- **Approved direction (Approach C):** **Atlas Intelligence** and **Atlas OS** are co-designed around a **shared, bidirectional System Interface contract**, security principal model, resource-governance model, and degraded-mode contract from the beginning.
- **Initial development host:** **macOS**, via the **macOS Platform Adapter** emulating/bridging the shared contract during active Atlas Intelligence development.
- **Learning-first OS policy:** **Atlas OS** implementation remains strictly gated by understanding the underlying systems concepts. No `operating-system/` components are implemented until the prerequisite concepts are mastered.

## Hard Architectural Invariants

1. **No LLM in the kernel or critical OS paths:** Boot, login/auth, process/memory isolation, scheduling, filesystem integrity, permission enforcement, audit logging, and recovery must **never** depend on LLM reasoning or probabilistic output.
2. **Unprivileged Intelligence principal:** **Atlas Intelligence** runs as an isolated, unprivileged service principal — **never** root and **never** an OS authority. It proposes actions; deterministic services enforce policy and execute authorized operations.
3. **One-way criticality:** If Atlas Intelligence is stopped, crashed, restarting, or overloaded, the operating environment degrades gracefully to a deterministic, usable OS without breaking core functionality or recovery.
4. **No direct host OS APIs in Intelligence:** `intelligence/` must **not** import or depend directly on macOS-specific, Linux-specific, or kernel-specific APIs.

## Current Scope vs. Long-Term Vision

| Aspect | Current Scope (Now) | Long-Term Vision |
|---|---|---|
| Architecture model | Single co-designed contract (**Approach C**); no implementation code yet | Native AI-native operating environment (**Atlas OS** + **Atlas Intelligence**) |
| Host platform | **macOS** via the **macOS Platform Adapter** (bridge/emulation) | **Atlas OS** via the **Atlas OS Platform Adapter** (native service binding) |
| Communication | Replaceable adapters, with **Discord** planned as the initial adapter | Multi-modal desktop experience and optional deferred **voice** pipeline |
| OS work | Learning-first study tied to shared contract questions (no OS code) | Custom OS components providing native AI service primitives behind the System Interface |
| Code in repo | None yet (scaffold, docs, ADRs, and skills) | Modular runtime, adapters, contract tests, and approved OS components |

## Five-Layer Responsibility Model

```mermaid
flowchart TB
    Exp["1. Atlas Experience\n(interface, desktop, future voice, fallback controls)"]
    Int["2. Atlas Intelligence\n(unprivileged service: orchestration, agents, memory,\nmodels, external tools, verification)"]

    subgraph Sys["3. System Interface (system-services/)"]
        Contract["Bidirectional Contract & Policy\n(commands, events, resource-pressure, supervision,\ndegraded-mode status, permissions, append-only audit)"]
        MacAdapter["macOS Platform Adapter\n(initial dev bridge)"]
        AtlasAdapter["Atlas OS Platform Adapter\n(future native binding)"]
        Contract <--> MacAdapter
        Contract <-. "future" .-> AtlasAdapter
    end

    subgraph OS["4. Operating System Layer (Kernel + Native OS Services)"]
        MacOS["macOS Host OS\n(initial development host)"]
        AtlasOS["Atlas OS\n(future: boot, kernel, memory, processes,\nfilesystem, drivers, networking, native AI services)"]
    end

    HW["5. Hardware\n(CPU, RAM, GPU/NPU, storage, network, audio, peripherals)"]

    Exp <--> Int
    Int <-- "commands & hints (down)" --> Contract
    Contract -. "events, pressure, health, degraded status (up)" .-> Int
    MacAdapter <--> MacOS
    AtlasAdapter <-. "future native integration" .-> AtlasOS
    MacOS --> HW
    AtlasOS --> HW
```

### Layer Responsibilities

| Layer | Responsibility | Must NOT Do |
|---|---|---|
| **1. Atlas Experience** (`experience/`) | User-facing input/output, communication adapters (Discord first), future desktop/voice, status/degraded-mode display, explicit approval prompts, and deterministic fallback controls bypassing Intelligence | Embed orchestration, memory storage, authorization policy, or direct OS calls |
| **2. Atlas Intelligence** (`intelligence/`) | Unprivileged, isolated service owning intent interpretation, planning, layered memory, provider-independent model routing, external tool execution, and high-level outcome verification | Run LLM logic in kernel, hold unrestricted OS privileges, grant/widen approvals, write directly to the audit store, or call macOS/Linux APIs |
| **3. System Interface** (`system-services/`) | Bidirectional platform-neutral contract, input validation, authoritative policy/approval enforcement, append-only audit ownership, supervision hooks, event filtering, resource-pressure signaling, and degraded-mode status | Contain LLM reasoning, trust model text for security decisions, or leak host-specific structs into `intelligence/` |
| **3b. Platform Adapters** (`macOS` / future `Atlas OS`) | Translate validated, authorized contract calls into host OS APIs/syscalls and normalize host events/signals into the shared contract | Plan actions, decide authorization policy, bypass System Interface checks, or widen requested scope |
| **4. Operating System** (**Kernel** + **Native OS Services**; macOS today, `operating-system/` future) | **Kernel:** deterministic isolation, scheduling, memory protection, IPC transport, drivers, low-level capability enforcement. **Native OS Services:** supervision, hard resource quotas, capability enforcement, event bus, app/process managers, recovery shell, and (long-term in Atlas OS) native AI service primitives | Depend on LLM output for boot, auth, isolation, scheduling, filesystem integrity, or recovery |
| **5. Hardware** *(external)* | Physical compute, RAM, accelerators, storage, network, audio, and peripherals | Be accessed directly by Experience or Intelligence |

## Bidirectional System Interface Contract

The System Interface operates in **both directions** around a shared, versioned, platform-neutral contract:

### Downstream (Atlas Intelligence → System Interface → Platform Adapter → OS)
- **Authorized host-system commands:** typed action requests following `Plan → Authorize → Execute → Verify`.
- **Resource hints:** optional workload priority/profile hints for local inference (advisory only; OS retains hard quotas).
- **Health / readiness heartbeats:** service lifecycle state reported to the supervisor.

### Upstream (OS → Platform Adapter → System Interface → Atlas Intelligence)
- **Structured, minimized events:** typed lifecycle/context events from **explicitly opted-in domains**, filtered and redacted before reaching `intelligence/`.
- **Resource-pressure / backpressure signals:** normalized levels (`normal`, `constrained`, `critical`) for memory, CPU, accelerator, thermal, and power contention.
- **Supervision & lifecycle signals:** start, graceful shutdown, pause/resume, backoff/restart notices.
- **Degraded-mode status:** authoritative service state broadcast to `experience/` and deterministic controls.

### Minimum Contract Requirements
1. **Typed, platform-neutral schema:** explicit inputs, outputs, events, and errors free of macOS/Linux-specific types.
2. **Action identity & correlation:** unique `action_id` and `correlation_id` linking plan → authorization → execution → verification.
3. **Explicit capability & risk tier:** declared operation name, capability scope, and risk tier (`read-only`, `reversible routine`, `sensitive`, `destructive / privileged`).
4. **Authorization reference:** required policy decision or bound single-use approval reference before execution.
5. **Timeouts & cancellation:** bounded execution time and cooperative cancellation semantics.
6. **Idempotency semantics:** explicitly declared retry safety; non-idempotent operations must not be retried blindly.
7. **Bounded outputs & safe errors:** capped payload sizes and structured error categories without secret leakage.
8. **Audit metadata:** minimal non-sensitive record written outside Intelligence's write authority.

## External Tool Execution vs. Host-System Operations

| Path | Location | Examples | Boundary Rule |
|---|---|---|---|
| **External tool execution** | `intelligence/tools/` | API clients, MCP remote tools, external integrations | Must not call host OS APIs directly; still validated, authorized, time-bounded, and size-capped |
| **Host-system operations** | `system-services/` → platform adapter → OS | Process/app lifecycle, host file actions, system events, resource signals | Must pass through the bidirectional System Interface contract, authorization gate, and active platform adapter |

## Action Lifecycle, Security Principal, Approvals & Audit

1. **Plan** (`intelligence/orchestration/`, `intelligence/agents/`) — proposes a typed action and risk metadata. Cannot self-authorize.
2. **Authorize** (`system-services/permissions/`) — deterministic policy engine running **outside Intelligence** evaluates risk tier, requester principal, and scope. Autonomous execution is allowed only for explicitly permitted low-risk actions; sensitive/external/destructive actions require explicit user approval.
3. **Execute** (`intelligence/tools/` for external tools; active platform adapter via `system-services/` for host-system operations) — runs only the exact authorized operation within timeouts and resource bounds.
4. **Verify** (`intelligence/verification/`) — checks post-conditions and structured outcomes before reporting completion.

### Security & Approval Controls
- **Principal separation:** Atlas Intelligence runs as an unprivileged service principal; it cannot grant, widen, or reuse its own permissions.
- **Approval binding:** each approval binds to exact action name, canonical parameters, target resource, risk tier, and requester/session.
- **Approval expiration:** approvals are **single-use** and **time-bounded** (short TTL; exact duration open). Expired or consumed approvals fail closed.
- **Reauthorization:** fresh approval is required on expiry, altered parameters/target, escalated risk tier, or retry scope changes.
- **Append-only audit ownership:** policy decisions, approvals, denials, and execution outcomes are recorded in an **append-only audit store owned by `system-services/permissions/` (outside Intelligence's write access)**. Logs exclude secrets and unnecessary sensitive payloads.

## Deterministic Degraded-Mode & Recovery Behaviour

Atlas must remain a working, safe computing environment across all Intelligence failure states:

| State | Expected Deterministic Behaviour |
|---|---|
| **Unavailable / crashed** | Core OS, shell, desktop, apps, files, networking, and recovery remain fully operational. `experience/` displays an *Intelligence unavailable* status. Queued non-critical AI tasks pause or fail cleanly. |
| **Restarting** | Supervisor applies bounded restart backoff to prevent crash loops. Pending approvals **expire and fail closed**. In-flight non-idempotent actions are **not** blindly replayed on restart. |
| **Overloaded** | Resource manager emits `constrained`/`critical` backpressure. Intelligence sheds optional/background tasks (e.g., memory consolidation), routes to lighter permitted local/free models, or returns busy/timeout errors. If it fails to yield, OS services throttle/stop the worker without harming user apps. |
| **Unable to decide / low confidence** | Fail closed for side-effecting actions. Surface clear options or fall back to deterministic UI/CLI control. Never guess on destructive actions. |

## Resource Governance & Event Privacy Boundaries

- **Resource governance:** Local inference (`intelligence/models/`) competes with interactive user apps for RAM, CPU, GPU/NPU, and power/thermal headroom. OS/System Interface owns hard quotas and preemption; Intelligence declares advisory hints and adapts to pressure signals.
- **Event privacy:** Raw high-volume telemetry (e.g., keystrokes, full screen capture, arbitrary process firehoses) is **never** sent to `intelligence/memory/` by default. Event ingestion requires:
  - explicit **opt-in domains**;
  - deterministic **filtering, minimization, and redaction** inside `system-services/system-events/` before crossing into `intelligence/`;
  - **rate limits** separating transient system events from durable episodic/semantic memory.

## macOS Adapter Limits (Development Host vs. Native Atlas OS)

macOS is the **initial development host**, not the final product. The **macOS Platform Adapter** cannot fully represent several long-term **Atlas OS** capabilities:

- **Dedicated unprivileged AI service isolation:** Local dev on macOS often runs under the user's UID; true kernel-enforced capability separation is limited compared to native Atlas OS.
- **Native append-only audit store:** On macOS, a host-user-owned process may still be able to tamper with local files unless isolated via separate OS accounts/permissions.
- **Fine-grained inference resource arbitration:** macOS manages global memory/thermal throttling internally and exposes limited per-service accelerator/NPU quota controls compared to native OS scheduling.
- **Structured app-lifecycle & intent events:** Many macOS apps lack uniform structured intent APIs; the adapter must **not** treat UI scripting/scraping quirks as core Atlas contracts.
- **Supervision & recovery integration:** macOS service management (`launchd`) approximates supervision, but does not provide Atlas OS-native degraded-mode or safe-mode boot semantics.

Contract tests against mock/fake adapters and the macOS adapter are used to keep these host limitations out of `intelligence/`.

## Repository Layout

```text
project-atlas/
├── intelligence/
│   ├── orchestration/
│   ├── agents/
│   ├── memory/
│   ├── models/
│   ├── tools/
│   └── verification/
├── operating-system/
│   ├── boot/
│   ├── kernel/
│   ├── memory/
│   ├── processes/
│   ├── filesystem/
│   ├── drivers/
│   └── networking/
├── system-services/
│   ├── permissions/
│   ├── process-manager/
│   ├── application-manager/
│   └── system-events/
├── experience/
│   ├── voice/
│   ├── desktop/
│   └── interface/
├── docs/
│   ├── architecture.md
│   ├── roadmap.md
│   └── adr/
├── .agents/
│   └── skills/
└── tests/
```

## Open Decisions (Intentionally Unresolved)

- **Kernel strategy:** build minimal kernel from scratch vs. existing kernel base (deferred until OS learning milestones complete).
- **Atlas OS implementation language:** C, Rust, or other (deferred with kernel choice).
- **IPC transport:** concrete transport beneath the logical System Interface contract (e.g., Unix sockets, gRPC, custom OS IPC).
- **Exact approval TTL values** and approval UX details.
- **Embedding model, vector dimensions, retention policy, and eval dataset** for `intelligence/memory/`.
- **Exact runtime stack and packaging** for Atlas Intelligence on macOS.
- **Voice architecture & local STT/TTS engines** (deferred per [ADR 0008](adr/0008-future-voice-architecture.md)).
