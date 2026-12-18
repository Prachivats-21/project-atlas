# Architecture Notes

> Status: Initial design scaffold (no implementation yet).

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
├── .agents/
│   └── skills/
└── tests/
```

## Layer Overview

```mermaid
flowchart TB
    Experience["experience/ (voice, desktop, interface)"] --> Intelligence["intelligence/ (orchestration, agents, memory, models, tools, verification)"]
    Intelligence --> Services["system-services/ (permissions, process-manager, application-manager, system-events)"]
    Services --> OS["operating-system/ (boot, kernel, memory, processes, filesystem, drivers, networking)"]
```

| Layer | Responsibility | Key Modules |
|---|---|---|
| `intelligence/` | Central reasoning, coordination, memory, model routing, tool integrations, and verification | `orchestration`, `agents`, `memory`, `models`, `tools`, `verification` |
| `experience/` | User-facing interaction layers (voice-first, desktop shell, alternate interfaces) | `voice`, `desktop`, `interface` |
| `system-services/` | Controlled autonomy, permissions, process/app lifecycle, and system event bus | `permissions`, `process-manager`, `application-manager`, `system-events` |
| `operating-system/` | Low-level OS layer (long-term standalone AI-native Linux target) | `boot`, `kernel`, `memory`, `processes`, `filesystem`, `drivers`, `networking` |
| `tests/` | Verification suites across layers | unit, integration, and contract tests |
| `docs/` | Architecture notes and ADRs | `architecture.md`, `adr/` |
| `.agents/skills/` | 14 reusable, project-agnostic agent skills | see [ADR 0001](adr/0001-agent-skills-taxonomy.md) |

## Cross-Cutting Constraints

- **No assumed paid model access:** Local (e.g., Ollama) and configured free/gateway routes (e.g., Magpie) are first-class options.
- **Controlled autonomy:** Routine actions may run autonomously; sensitive or destructive actions pass through `system-services/permissions/` for explicit approval.
- **Explicit trust boundaries:** User input, voice transcripts, tool arguments/outputs, system events, and retrieved memories are treated as untrusted data.
- **Least privilege and secret hygiene:** No credentials in source code, prompts, logs, or committed config.
- **Platform progression:** Initial runtime target on **macOS (Apple Silicon)** via `system-services/` abstractions; long-term standalone AI-native environment in `operating-system/`.
- **Reusability:** Skills in `.agents/skills/` remain project-agnostic.

## Open Questions

- Exact runtime stack and IPC boundary between `experience/`, `intelligence/`, and `system-services/`.
- Voice pipeline choices (STT, wake/activation, TTS, local vs. optional remote).
- Permission policy tiers and approval UX in `system-services/permissions/`.
- Embedding model selection and vector dimensions for `intelligence/memory/`.
- Concrete scope for `operating-system/` (existing Linux base vs. custom components).
