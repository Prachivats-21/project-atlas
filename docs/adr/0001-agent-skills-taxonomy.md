# ADR 0001: Agent Skills Taxonomy

- **Status:** Accepted
- **Date:** 2026-12-19

## Context

Project Atlas spans architecture, orchestration, backend services, Discord interactions, MCP integrations, persistence, memory, model routing, testing, security, GitHub workflows, research, review, and documentation. Without clear boundaries, agent instructions overlap and drift across sessions.

## Decision

Store 14 reusable, non-overlapping skills inside `.agents/skills/<name>/SKILL.md` using standard YAML frontmatter (`name` and `description`):

1. `system-architect`
2. `agent-orchestration`
3. `research-analyst`
4. `critical-reviewer`
5. `github-engineer`
6. `python-backend`
7. `discord-bot-engineer`
8. `mcp-engineer`
9. `database-engineer`
10. `test-engineer`
11. `security-reviewer`
12. `technical-writer`
13. `memory-architect`
14. `model-router`

Keep each skill reusable across projects rather than hard-coding Project Atlas internals into the skill files.

## Consequences

- Each role has an explicit scope, workflow, failure guidance, and reference list.
- Storing the 14 skills in this repository keeps Project Atlas self-contained when cloned or shared.
- Revisit if two skills consistently overlap or a new specialized boundary emerges.

## Revision (2026-12-19): Active vs. Planned and Learning vs. Implementation Skills

With Project Atlas split into **Atlas Intelligence** (active development) and **Atlas OS** (learning-first track), the taxonomy is extended without altering the 14 existing skills:

- **Active skills (14):** All 14 skills listed above remain installed under `.agents/skills/<name>/SKILL.md` and support Atlas Intelligence and shared engineering workflows.
- **Planned skills (not generated yet):** Future capabilities are tracked in [`.agents/skills/README.md`](../../.agents/skills/README.md) and split into:
  - **Learning-oriented skills:** computer architecture, systems programming, OS fundamentals/kernel concepts, memory/process management, and filesystems/networking tutors.
  - **Implementation-oriented skills:** System Interface contracts, macOS platform adapter, deferred OS kernel/systems engineering, and deferred voice pipeline engineering.

Do not generate OS implementation skills until the prerequisite learning concepts are understood.
