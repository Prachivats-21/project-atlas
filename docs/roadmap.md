# Roadmap

Project Atlas is **one co-designed AI-native operating environment** (**Approach C**), developed incrementally around a **shared, bidirectional System Interface contract**:

- **Shared Architecture & Contracts** anchor both active development and OS learning from day one.
- **Atlas Intelligence** is actively developed on **macOS** via the **macOS Platform Adapter** (and validated against mock/fake adapters).
- **Atlas OS** follows a **learning-first track** tied directly to the shared contract primitives — do **not** implement `operating-system/` components until the underlying concepts are understood.

## Track 1: Shared AI-Native Architecture & Contracts *(Foundation)*

1. **Core invariants & responsibility model** ([architecture.md](architecture.md), [ADR 0004](adr/0004-os-development-strategy.md))
   - Lock the no-LLM-in-kernel invariant, unprivileged Intelligence principal, and one-way criticality rule.
2. **Bidirectional System Interface v0** ([ADR 0005](adr/0005-system-interface-and-platform-adapters.md))
   - Define platform-neutral contracts **before** building host-system tools: typed commands, `action_id`/`correlation_id`, capability & risk tier, auth reference, timeouts/cancellation, idempotency, bounded outputs, structured errors, opt-in minimized events, resource-pressure signals, supervision hooks, and degraded-mode status.
   - Include mock/fake adapters in `tests/` to verify contract compliance independent of macOS quirks.
3. **Security principal, approvals & audit boundary** ([ADR 0006](adr/0006-controlled-autonomy-and-permissions.md))
   - Policy enforcement outside Intelligence, bound single-use expiring approvals, reauthorization rules, and append-only audit ownership.
4. **Degraded-mode & recovery specification**
   - Define deterministic behavior for *unavailable*, *restarting*, *overloaded*, and *low-confidence / indeterminate* states.

## Track 2: Atlas Intelligence *(Active Development on macOS)*

1. **Runtime foundations**
   - Configuration, structured logging, error handling, and strict platform independence inside `intelligence/` (no direct macOS/Linux APIs).
2. **Model routing & resource awareness** (`intelligence/models/`, [ADR 0003](adr/0003-provider-independent-model-routing.md))
   - Provider-independent contract, versioned capability registry, local-first Ollama + optional Magpie gateway, benchmarks, deterministic fallback, and response to `normal`/`constrained`/`critical` resource-pressure signals.
3. **Memory & event privacy** (`intelligence/memory/`, [ADR 0002](adr/0002-layered-memory-architecture.md))
   - Layered episodic, semantic, and procedural memory with provenance, consolidation, contradiction handling, deletion propagation, and opt-in event filtering/minimization prior to persistence.
4. **Orchestration** (`intelligence/orchestration/`, `intelligence/agents/`)
   - Central orchestrator loop, bounded delegation, and explicit **Plan → Authorize → Execute → Verify** lifecycle.
5. **Tool execution** (`intelligence/tools/` and host-system operations via `system-services/`)
   - **External tool execution:** MCP-backed and API tools inside `intelligence/tools/` (no direct host OS APIs).
   - **Host-system operations:** strictly behind the minimum bidirectional System Interface contract and the **macOS Platform Adapter** (documenting host emulation limits).
6. **Verification & contract tests** (`intelligence/verification/`, `tests/`)
   - Unit, integration, degraded-mode, and platform-neutral contract tests (mock + macOS adapters).
7. **Discord communication adapter** (`experience/interface/`, [ADR 0007](adr/0007-replaceable-communication-interfaces.md))
   - Initial replaceable communication adapter translating Discord messages, status, and approval prompts without leaking chat-turn assumptions into core contracts.

## Track 3: Atlas OS *(Learning-First & Future Native Realization)*

Each stage is gated by understanding the underlying concepts **before** writing `operating-system/` implementation code ([ADR 0004](adr/0004-os-development-strategy.md)). Study ties directly to the shared Atlas contract questions:

1. **Computer architecture** — CPUs, registers, ISA, virtual/physical memory, interrupts, buses *(how hardware isolates inference from user apps)*.
2. **Systems programming** — low-level memory safety, ABI, build/link toolchains *(safe IPC and service boundaries; language remains open)*.
3. **OS fundamentals** — boot sequence, privilege levels, syscalls, concurrency, synchronization *(deterministic non-LLM boot and recovery)*.
4. **Kernel concepts** (`operating-system/boot/`, `operating-system/kernel/`) — minimal kernel design, traps/interrupts, syscall boundaries *(kernel choice remains open)*.
5. **Memory management** (`operating-system/memory/`) — paging, virtual memory, allocators, protection *(hard quotas for local inference workers)*.
6. **Process management & supervision** (`operating-system/processes/`) — scheduling, context switching, IPC, backoff supervision *(supervising Atlas Intelligence safely)*.
7. **Filesystems & audit storage** (`operating-system/filesystem/`) — VFS, inodes, persistence, permissions *(tamper-resistant append-only audit store)*.
8. **Drivers, networking & native AI services** (`operating-system/drivers/`, `operating-system/networking/`) — device abstractions, egress controls, typed native event streams, and the future **Atlas OS Platform Adapter**.

## Deferred Experience Capabilities

- **Desktop experience** (`experience/desktop/`) — local visual shell and deterministic fallback controls atop the shared contract.
- **Voice** (`experience/voice/`, [ADR 0008](adr/0008-future-voice-architecture.md)) — deferred local-first STT/TTS pipeline plugged into the same channel-neutral contract.
