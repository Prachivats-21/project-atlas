# Agent Skills Taxonomy

This directory holds reusable, project-agnostic agent skills following the standard `SKILL.md` format (`name` and `description` YAML frontmatter).

See [ADR 0001](../../docs/adr/0001-agent-skills-taxonomy.md) for the taxonomy decision.

## Skill Categories

Skills are classified along two dimensions:
- **Status:** **Active** (present in this directory today) vs. **Planned** (not generated yet).
- **Orientation:** **Implementation-oriented** (designing, building, verifying, or operating systems) vs. **Learning-oriented** (guided study, concept explanation, and exercise-based mastery before implementation).

## Active Skills (14)

All 14 skills below are currently installed under `.agents/skills/<name>/SKILL.md` and support the **Atlas Intelligence** track and shared engineering workflows.

| Skill | Orientation | Primary Scope |
|---|---|---|
| `system-architect` | Implementation | System boundaries, architecture decisions, tradeoffs, ADRs |
| `agent-orchestration` | Implementation | Multi-agent task decomposition, delegation, coordination |
| `research-analyst` | Learning / Research | Evidence-based technical research and source comparison |
| `critical-reviewer` | Implementation | Independent review of designs, code, plans, and docs |
| `github-engineer` | Implementation | Git workflows, repositories, pull requests, Actions |
| `python-backend` | Implementation | Python services, APIs, workers, and integrations |
| `discord-bot-engineer` | Implementation | Discord commands, events, permissions, deployment |
| `mcp-engineer` | Implementation | MCP clients, servers, tools, resources, protocol lifecycle |
| `database-engineer` | Implementation | Relational/document schemas, migrations, queries, indexes |
| `test-engineer` | Implementation | Test strategy, automation, and failure diagnosis |
| `security-reviewer` | Implementation | Threat modeling, security audits, and mitigations |
| `technical-writer` | Implementation | Verified technical docs, references, runbooks |
| `memory-architect` | Implementation | Episodic/semantic/procedural memory, LangMem, LangGraph, pgvector |
| `model-router` | Implementation | Provider abstraction, Magpie/Ollama, benchmarking, fallback |

## Planned Skills (Not Generated Yet)

These capabilities are deferred until the **Atlas OS** learning track or **System Interface** integration reaches them. Do **not** generate OS implementation skills until the prerequisite learning concepts are understood.

### Planned Learning-Oriented Skills (Atlas OS Learning Track)

| Planned Capability | Focus |
|---|---|
| Computer architecture & hardware tutor | CPUs, registers, ISA, virtual/physical memory basics, interrupts, buses |
| Systems programming tutor | Low-level memory safety, C/Rust fundamentals, ABI, build/link toolchains |
| OS fundamentals & kernel concepts tutor | Boot sequence, privilege rings, syscalls, scheduling, concurrency, synchronization |
| Memory & process management tutor | Paging, virtual memory, allocators, context switching, IPC |
| Filesystems & networking tutor | Inodes, VFS, storage stacks, sockets, network protocol basics |

### Planned Implementation-Oriented Skills (System Interface & Future OS)

| Planned Capability | Focus |
|---|---|
| `system-interface-engineer` | Platform-neutral contracts, IPC, and adapter boundaries |
| `macos-adapter-engineer` | macOS platform adapter implementation (initial Atlas Intelligence host) |
| `os-kernel-engineer` | Bootloader, kernel primitives, interrupts, syscall boundary (deferred) |
| `os-systems-engineer` | Memory/process managers, filesystems, drivers, networking stack (deferred) |
| `voice-pipeline-engineer` | STT/TTS/audio session integration for future `experience/voice/` (deferred) |
