# ADR 0006: Controlled Autonomy and Permissions

- **Status:** Proposed
- **Date:** 2026-12-19

## Context

A persistent AI runtime capable of executing tools, managing processes, and interacting with external services introduces real security and safety risks. Prompt instructions alone are not a reliable enforcement boundary against misuse, misinterpretation, or prompt injection.

## Decision

Enforce **controlled autonomy** in code inside `system-services/permissions/` rather than relying solely on model prompts:

- Classify actions by risk tier (e.g., **read-only**, **reversible routine**, **sensitive / external side effects**, **destructive / privileged**).
- Routine low-risk actions may execute autonomously when explicitly allowed by policy.
- Sensitive, external, privileged, or destructive actions require explicit user approval before execution.
- Treat all user input, external messages, tool arguments/outputs, retrieved memories, and system events as untrusted data — none may escalate permissions.
- Log permission decisions and execution outcomes safely without recording secrets or unnecessary sensitive payloads.

## Consequences

- Reduces blast radius from model errors or prompt injection.
- Requires designing a minimal, low-friction approval flow so users do not suffer approval fatigue.
- Revisit once the initial tool set and communication adapter approval UX are specified.

## Revision (2026-12-23): Security Principal, Audit Ownership & Degraded-Mode Safety

Aligned with **Approach C** (original status preserved as **Proposed**):

- **Explicit four-stage lifecycle:** **Plan** (`intelligence/orchestration/`, `intelligence/agents/`) → **Authorize** (`system-services/permissions/`) → **Execute** (`intelligence/tools/` or platform adapter) → **Verify** (`intelligence/verification/`). Planning cannot self-authorize; execution cannot bypass authorization.
- **Security principal:** **Atlas Intelligence** runs as an **unprivileged, isolated service principal** — never root and never an OS authority. On macOS dev hosts where full UID/capability separation may be approximated, treat this as a documented adapter limitation rather than weakening the contract.
- **Append-only audit ownership:** Policy decisions, approvals, denials, and execution outcomes are recorded in an **append-only audit store owned by `system-services/permissions/` outside Atlas Intelligence's write authority**.
- **Approval binding:** Each approval binds to the exact action name, canonical parameters, target resource, risk tier, and requester/session. An approval cannot be reused for altered arguments or a different target.
- **Approval expiration:** Approvals are **single-use** and **time-bounded** (short TTL; exact durations open). Expired or consumed approvals fail closed.
- **Reauthorization:** Fresh approval is required if an approval expires, action parameters or target change, risk tier escalates, or a retry alters side-effect scope.
- **Degraded-mode / restart rule:** If Atlas Intelligence crashes, restarts, or becomes unavailable, pending approvals **expire and fail closed**, and in-flight non-idempotent actions are **not** blindly replayed. Low-confidence or indeterminate decisions fail closed for side-effecting actions.
