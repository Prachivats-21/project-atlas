# Architecture Notes

> Status: Initial design scaffold (no implementation yet).

## Scope

Project Atlas is initialized with reusable agent skills under `.agents/skills/` and these baseline architecture notes and ADRs. Application code is intentionally deferred until requirements and runtime boundaries are finalized.

## Target Components

```mermaid
flowchart LR
    User["User (Discord / CLI)"] --> Bot["Discord Bot Interface"]
    Bot --> Core["Python Backend / Orchestrator"]
    Core --> Router["Model Router"]
    Core --> Memory["Memory Layer"]
    Core --> MCP["MCP Integrations"]
    Router --> Magpie["Magpie (optional gateway)"]
    Router --> Ollama["Ollama (local models)"]
    Memory --> PG["PostgreSQL + pgvector"]
```

| Component | Responsibility | Governing Skill |
|---|---|---|
| Backend / Core | Service APIs, workers, validation, lifecycle | `python-backend` |
| Discord Interface | Commands, events, permissions, ack deadlines | `discord-bot-engineer` |
| Orchestration | Task decomposition, delegation, integration | `agent-orchestration` |
| Model Router | Provider abstraction, capability registry, fallback, local-first routing | `model-router` |
| Memory Layer | Episodic, semantic, and procedural memory; consolidation & contradiction handling | `memory-architect` |
| Persistence | Relational schema, migrations, indexing, vector extension ops | `database-engineer` |
| Tool Integrations | MCP clients/servers, schemas, bounded tool outputs | `mcp-engineer` |
| Quality & Security | Testing strategy, independent reviews, threat modeling | `test-engineer`, `critical-reviewer`, `security-reviewer` |
| Research & Docs | Evidence-backed analysis and verified technical documentation | `research-analyst`, `technical-writer` |
| Repo & Architecture | Git/GitHub workflows, system boundaries, ADRs | `github-engineer`, `system-architect` |

## Cross-Cutting Constraints

- **No assumed paid model access:** Local (e.g., Ollama) and configured free/gateway routes (e.g., Magpie) must be supported as first-class options.
- **Explicit trust boundaries:** User input, Discord messages, MCP tool arguments/outputs, and retrieved memories are treated as untrusted data.
- **Least privilege and secret hygiene:** No credentials in source code, prompts, logs, or committed config.
- **Reusability:** Skills in `.agents/skills/` remain project-agnostic.

## Open Questions

- Exact deployment target (local workstation vs. self-hosted server vs. cloud).
- Embedding model selection and vector dimensions for `pgvector`.
- Required Discord intents, slash commands, and authorization model.
- Initial MCP servers/tools and confirmation policy for side-effecting calls.
- Primary benchmark tasks for comparing local/free models in the router.
