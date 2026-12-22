# ADR 0005: System Interface and Platform Adapter Architecture

- **Status:** Proposed
- **Date:** 2026-12-19

## Context

Atlas Intelligence begins development on **macOS**, while the long-term target is integration with **Atlas OS**. If core reasoning, memory, orchestration, or tool code calls macOS-specific or Linux-specific APIs directly, Atlas Intelligence becomes tightly coupled to the initial host and expensive to migrate.

## Decision

Introduce **System Interface** (`system-services/`) as the strict boundary between **Atlas Intelligence** (`intelligence/`) and platform-specific capabilities:

- `intelligence/` must **not** import or depend directly on macOS-specific or Linux-specific APIs.
- All host capabilities (permissions, process management, application management, system events) are defined as platform-neutral contracts inside `system-services/`.
- Platform-specific implementations live behind replaceable **platform adapters**:
  - **macOS Platform Adapter:** initial adapter supporting active development on macOS.
  - **Atlas OS Platform Adapter:** future adapter enabling integration with `operating-system/`.
- Physical **Hardware** is never accessed directly by Atlas Experience or Atlas Intelligence.

## Consequences

- Decouples Atlas Intelligence development from Atlas OS progress.
- Makes OS-specific behavior testable through mock/fake adapters in `tests/`.
- Adds an upfront interface-design step before implementing host actions.
- Revisit once concrete capabilities needed by Atlas Intelligence (process control, app launch, file access, notifications, events) are enumerated.

## Revision (2026-12-23): Bidirectional System Interface & Adapter Limits

Aligned with **Approach C** (original status preserved as **Proposed**):

- **Bidirectional contract (not one-way adapter):**
  - **Downstream (Intelligence → OS):** typed, authorized host-system commands (`Plan → Authorize → Execute → Verify`), advisory inference resource hints, and health heartbeats.
  - **Upstream (OS → Intelligence):** typed, minimized opt-in events; resource-pressure/backpressure signals (`normal`, `constrained`, `critical`); supervision/lifecycle hooks (start, shutdown, pause/resume, restart backoff); and authoritative degraded-mode status.
- **Distinct responsibilities:**
  - **System Interface** (`system-services/`): bidirectional platform-neutral contract, validation, policy/authorization enforcement, append-only audit ownership, event filtering, and structured errors.
  - **Platform Adapters** (`macOS Platform Adapter`, future `Atlas OS Platform Adapter`): translate validated, authorized calls to host OS APIs/syscalls and normalize host signals; never plan actions, decide policy, or widen scope.
  - **OS Services / Kernel** (macOS host today; future Atlas OS): deterministic isolation, scheduling, memory, processes, filesystem, drivers, networking, hard quotas, and (long-term in Atlas OS) native AI service primitives.
- **Minimum contract requirements:** typed platform-neutral schemas, `action_id`/`correlation_id`, declared capability and risk tier, authorization/approval reference, timeouts and cancellation, explicit idempotency semantics, bounded outputs, structured errors, and minimal audit metadata.
- **External tools vs. host-system operations:** external/API/MCP tool execution lives in `intelligence/tools/` and must not access host OS APIs directly; host-system operations go strictly through the System Interface and active platform adapter.
- **macOS adapter limits:** macOS is an initial development host and cannot fully emulate future native Atlas OS capabilities (kernel-enforced unprivileged AI principal isolation, tamper-resistant audit ownership, fine-grained per-service accelerator/NPU quotas, uniform structured app-intent events, and OS-native degraded-mode/safe-mode boot). IPC transport remains open.
