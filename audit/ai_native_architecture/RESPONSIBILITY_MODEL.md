# Responsibility Model — Project Atlas (AI-Native Operating Environment)

> **Purpose:** Define clear, non-overlapping responsibilities across the **Kernel**, **Native OS Services**, **Atlas Intelligence**, and **Atlas Experience** layers, including concrete interaction flows and degraded-mode behavior.
> **Status:** Architectural recommendation for review (not an implemented spec or accepted ADR).

---

## 1. Core Architectural Rule

**Criticality flows downward; intelligence flows laterally/advisory.**

- Critical OS correctness, isolation, authorization enforcement, and recovery must **never** depend on LLM reasoning or probabilistic output.
- **Atlas Intelligence** may observe authorized signals, interpret intent, plan actions, route models, manage durable knowledge, invoke external tools, and verify outcomes — **never** execute privileged operations directly or grant its own permissions.

---

## 2. Four-Layer Responsibility Matrix

| Dimension | **Kernel** (`operating-system/kernel`, future) | **Native OS Services** (`system-services/` + OS layer) | **Atlas Intelligence** (`intelligence/`) | **Atlas Experience** (`experience/`) |
|---|---|---|---|---|
| **Primary role** | Hardware abstraction, isolation, deterministic execution | Policy enforcement, supervision, events, lifecycle, resource budgets, audit | Reasoning, planning, memory, model routing, external tools, verification | User-facing input, output, status, and explicit approval UI |
| **LLM / probabilistic code?** | **Never** | **Never** (deterministic code only) | **Yes** (bounded, routed via `intelligence/models/`) | No core reasoning (display/capture only) |
| **Privilege level** | Ring 0 / kernel space | Scoped system daemons / least privilege per service | **Unprivileged, isolated service principal** | User-session privilege |
| **Process management** | Context switching, thread scheduling, address spaces, traps | Supervises service lifecycles, restarts Intelligence, exposes allowed process actions | Interprets user goals; *requests* allowed process ops via System Interface | Shows status/controls; lets user inspect/stop processes directly |
| **Resource allocation** | Physical page/CPU/device enforcement, OOM protection | Sets quotas/cgroups/budgets; emits thermal, battery, RAM, GPU pressure signals | Declares inference hints; adapts (smaller model, shed background work) under pressure | Displays degraded/busy state or lets user pause AI work |
| **Application lifecycle** | Launches/terminates processes on authorized syscall | Manages app manifests, capabilities, focus/window state, structured intent hooks | Brokers intents across apps via System Interface | Surfaces windows, notifications, commands, future voice |
| **System events** | Low-level interrupts, hardware/process notifications | Normalizes, filters, rate-limits, and routes typed events to authorized subscribers | Subscribes to minimized opted-in events; consolidates relevant context | Renders notifications/alerts; captures user input |
| **Permissions & auth** | Enforces low-level memory/capability/UID boundaries | **Authoritative owner** of risk tiers, policy rules, approval bindings/TTLs, append-only audit log | **Requester only.** Submits proposed plan + risk metadata; cannot approve or widen scope | Presents bound approval prompts to the user and relays explicit decision |
| **Memory / state** | Kernel structures, page tables | OS config, service state, append-only audit store, recovery state | Episodic, semantic, and procedural memory (`intelligence/memory/`) with provenance | Transient session/UI state (no authoritative long-term memory) |
| **External tools** | None | Network/sandbox enforcement, egress policy | Executes MCP/API tools (`intelligence/tools/`) under policy & bounds | Displays tool results/errors |
| **Verification** | Hardware/invariant checks | Post-condition enforcement for OS invariants (e.g., quota held, auth valid) | High-level goal/outcome verification (`intelligence/verification/`) | Shows verified vs. failed/unverified state to user |
| **Failure / recovery** | Panic/trap handling, safe boot | Deterministic restart backoff, degraded-mode switch, TTY/safe-mode access | Graceful task cancellation, idempotent cleanup, state persistence | Always-available fallback controls bypassing Intelligence |

---

## 3. Concrete Interaction Examples

### Example 1: User asks to close a misbehaving application and restart a local service
1. **Atlas Experience** receives user request (via Discord adapter or future desktop UI) and sends normalized intent to **Atlas Intelligence**.
2. **Atlas Intelligence (`Plan`)** resolves which app/service the user means using allowed metadata and memory, checks risk tier, and emits two typed action requests with `action_id` + `correlation_id`.
3. **Native OS Services (`Authorize`)** validates schema, checks requester identity, classifies risk tier (e.g., *reversible routine* vs. *sensitive* if unsaved work or privileged service), and if required generates a **single-use, time-bounded approval challenge** bound to exact target PID/service + canonical parameters.
4. **Atlas Experience** renders the approval prompt; the user approves.
5. **Native OS Services (`Execute`)** verifies the approval is unexpired, unconsumed, and matches the exact action, calls the active platform adapter (macOS today; Atlas OS future), and records an immutable audit entry.
6. **Kernel** performs the deterministic process signal/termination and isolation checks.
7. **Atlas Intelligence (`Verify`)** queries the resulting service state through the System Interface and reports verified success or structured failure to **Atlas Experience**.

### Example 2: Local LLM inference causes memory & thermal pressure
1. **Kernel** detects high memory pressure / thermal throttling.
2. **Native OS Services (resource manager)** emits a structured `resource_pressure(level=high, domain=memory|thermal)` signal and enforces hard memory caps so user apps remain responsive.
3. **Atlas Intelligence (`intelligence/models/`)** receives the pressure signal, cancels low-priority background work (e.g., memory consolidation), switches routing to a smaller local model (if permitted by policy) or pauses inference, and logs safe metrics.
4. **If Intelligence fails to yield:** **Native OS Services** throttles or terminates the Intelligence worker — **never** freezing the desktop or killing unrelated user apps.

### Example 3: Atlas Intelligence crashes or is unavailable during boot/daily use
1. **Kernel** boots normally and starts core deterministic **Native OS Services** (networking, storage, display/session, permissions, supervisor, recovery shell).
2. Supervisor attempts to start **Atlas Intelligence** with bounded restart backoff.
3. While Intelligence is down, restarting, or unready:
   - `experience/` shows a clear **degraded-mode status** (*Intelligence unavailable*).
   - Conventional desktop, app launch, terminal/shell, files, networking, and settings continue working normally with **zero LLM dependency**.
   - Pending approvals **expire and fail closed**; in-flight non-idempotent actions are **not** blindly replayed on restart.
4. When Intelligence recovers, it reloads persisted state, checks health, clears paused background queues intentionally, and resumes normal advisory operation.

### Example 4: Untrusted external content attempts prompt injection to run a destructive host command
1. **Atlas Intelligence** fetches an external document via an MCP tool (`intelligence/tools/`). The content is tagged untrusted data.
2. Suppose the model is tricked into proposing `delete_directory("/Users/.../important")`.
3. **Atlas Intelligence (`Plan`)** submits the proposed host-system operation to **Native OS Services (`Authorize`)**.
4. **Native OS Services (`permissions/`)** does **not** trust model text or external content: it evaluates deterministic policy, detects `destructive / privileged`, refuses autonomous execution, and requires fresh explicit user approval bound to that exact path and action.
5. Even if the user ignores or denies it (or approval expires), **nothing executes**, and the denied attempt is recorded in the append-only audit store outside Intelligence's write access.

### Example 5: Ordinary deterministic OS operation (no AI involved)
1. User clicks a file, types in a terminal, switches Wi-Fi, or runs a compiler.
2. **Atlas Experience** → **Native OS Services** → **Kernel** → **Hardware**.
3. **Atlas Intelligence** is **not** in the critical path at all. It only sees a minimized event *if* the user explicitly opted that domain into context sharing.

---

## 4. Boundary Checklist (Quick Test for Any Future Feature)

Before adding a feature, ask:
1. *Does this still work if Atlas Intelligence is killed right now?* If not, and it's a core OS function, it is in the wrong layer.
2. *Could a bad LLM output bypass authorization or corrupt the audit trail?* If yes, enforcement belongs in **Native OS Services** / **Kernel**, not prompts.
3. *Does Intelligence call a macOS/Linux/kernel API directly?* If yes, it violates the **System Interface** boundary.
4. *Is raw high-volume telemetry dumped into memory without filtering and minimization?* If yes, add policy filtering in the event bus before `intelligence/memory/`.
