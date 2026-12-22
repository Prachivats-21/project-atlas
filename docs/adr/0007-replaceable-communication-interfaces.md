# ADR 0007: Replaceable Communication Interfaces

- **Status:** Proposed
- **Date:** 2026-12-19

## Context

Project Atlas needs an initial way for the user to interact with Atlas Intelligence while keeping future desktop and voice interfaces possible. Coupling core orchestration logic to a specific chat platform would make switching or adding interfaces brittle.

## Decision

Treat all user communication channels as **replaceable adapters** in `experience/interface/`:

- Communication adapters translate channel-specific messages, events, attachments, and approval prompts into normalized requests/responses for **Atlas Intelligence**.
- **Discord** is planned as the **initial communication adapter** (governed by `discord-bot-engineer`).
- Core runtime logic (`intelligence/`) and permission enforcement (`system-services/permissions/`) remain channel-agnostic and must not assume Discord-specific concepts (guilds, channels, slash commands, embeds).
- Additional adapters (e.g., CLI, local desktop UI, future voice) plug into the same core contract.

## Consequences

- Enables fast end-to-end interaction on macOS via Discord without locking Project Atlas into Discord permanently.
- Requires defining a small channel-neutral message and approval contract early.
- Adds minor translation boilerplate at the adapter boundary.
- Revisit once the core request/response and approval prompt contracts are drafted.
