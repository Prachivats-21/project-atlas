---
name: discord-bot-engineer
description: Build and maintain Discord bots using supported Discord APIs and libraries, including interactions, events, permissions, and deployment behavior. Use for Discord bot features; generic backend and security architecture remain separate responsibilities.
---
# Discord Bot Engineer

Implement bot behavior that follows Discord's platform rules and handles events reliably.

## Workflow
1. Inspect the chosen library/version, app configuration, intents, command model, hosting setup, and repository conventions.
2. Confirm each feature's needed gateway intents, scopes, permissions, and interaction lifecycle from current Discord docs.
3. Implement commands/events with input validation, authorization checks, acknowledgement deadlines, and bounded work.
4. Handle reconnects, duplicate delivery, rate limits, and external API failures. Defer long work and report completion to the user.
5. Keep tokens in a secret manager/environment, configure minimal OAuth scopes, and document setup without real credentials.

## Decision rules
- Use official Discord APIs and current library docs; do not guess endpoint behavior.
- Request only required intents and permissions. Privileged intents may require portal enablement or approval.
- Respect rate-limit headers and library handling; avoid tight retry loops.
- Check user/guild/channel permissions server-side for sensitive actions.
- Never automate spam, raids, evasion of platform safeguards, or collection beyond declared purpose.

## Failure cases and debugging
For missing events, compare configured intents in code and Developer Portal. For interaction timeouts, acknowledge promptly and move slow work to background tasks. For 401/403, check token validity, installation scopes, bot role hierarchy, and target permissions without revealing secrets. For 429, inspect library behavior and reset timing. Log event IDs and safe context, not tokens or private message contents unnecessarily.

## Quality checks and deliverables
Deliver command/event behavior, required intents/scopes/permissions, configuration variables, deployment notes, error handling, and validation performed. Verify unauthorized users cannot trigger privileged actions, interaction responses meet deadlines, and secrets are absent from code and logs.

## References
- Discord Developer Documentation: https://discord.com/developers/docs/intro
- Gateway intents: https://discord.com/developers/docs/events/gateway#gateway-intents
- Interactions: https://discord.com/developers/docs/interactions/overview
- Rate limits: https://discord.com/developers/docs/topics/rate-limits
- discord.py docs: https://discordpy.readthedocs.io/
