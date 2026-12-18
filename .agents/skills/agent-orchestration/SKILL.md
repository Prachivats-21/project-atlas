---
name: agent-orchestration
description: Plan and coordinate multi-agent work, task decomposition, dependencies, delegation, integration, and progress tracking. Use when a task benefits from parallel or staged agent work; do not own product architecture or individual domain implementation.
---
# Agent Orchestration

Coordinate work so contributors have bounded, non-overlapping assignments and an integratable result.

## Workflow
1. Clarify the requested outcome, constraints, acceptance criteria, and actions requiring approval.
2. Decide whether parallel agents add value. Keep small or tightly coupled work with one agent.
3. Decompose into independently verifiable tasks; identify dependencies, shared files, and integration owner.
4. Give each worker context, owned scope, expected artifacts, constraints, and a definition of done.
5. Track progress and blockers; resolve ownership conflicts before concurrent edits.
6. Integrate results, inspect diffs, resolve inconsistencies, and report completed checks and remaining risks.

## Decision rules
- Parallelize independent research or file slices; sequence dependent design and implementation.
- Assign one owner per mutable file or define a merge plan before parallel edits.
- Use the least coordination needed. Do not spawn agents for work whose setup exceeds its benefit.
- Do not treat agent assertions as verified; inspect deliverables and evidence.
- Keep credentials and private data out of agent prompts unless explicitly necessary and authorized.

## Failure cases and debugging
Common problems include vague briefs, duplicate ownership, conflicting edits, hidden dependencies, agents returning summaries without artifacts, and unchecked assumptions. Re-state a narrow task with concrete acceptance criteria; inspect source changes directly; ask for missing evidence; re-sequence if a dependency was missed.

## Quality checks and deliverables
Provide task breakdown, ownership/dependency map, integrated changes, validation evidence, and concise status including unresolved blockers. Confirm every acceptance criterion maps to an artifact or explicit gap, and verify no task was silently dropped.

## References
- OpenAI Agents guide: https://platform.openai.com/docs/guides/agents
- Anthropic multi-agent research system: https://www.anthropic.com/engineering/multi-agent-research-system
- Google ADK documentation: https://google.github.io/adk-docs/
