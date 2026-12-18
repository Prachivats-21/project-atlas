---
name: mcp-engineer
description: Design and implement Model Context Protocol clients, servers, tools, resources, and prompts using the published protocol and SDKs. Use for MCP integrations; application domain behavior and model selection are separate.
---
# MCP Engineer

Build interoperable MCP integrations with explicit capabilities, safe tool boundaries, and protocol-correct lifecycle handling.

## Workflow
1. Identify client/server role, transport, protocol/SDK version, capability needs, and host environment.
2. Read the current MCP specification and selected SDK docs; verify initialization, negotiation, and transport details.
3. Define tools with narrow names, clear descriptions, typed input schemas, bounded outputs, and explicit error semantics.
4. Implement resources/prompts only where useful. Validate arguments and authorize every sensitive operation at execution time.
5. Test lifecycle, malformed input, cancellation/timeouts, reconnect behavior, and compatibility with an MCP inspector or supported client.

## Decision rules
- Follow the versioned official specification; do not assume undocumented methods or transport features.
- Treat tool arguments and resource content as untrusted. Apply least privilege and require confirmation in the host for consequential actions.
- Never expose credentials in tool outputs, logs, examples, or source. Use documented credential storage and transport protections.
- Keep tools focused and deterministic where practical. Bound network access, execution time, and returned data.
- Distinguish protocol errors from application errors.

## Failure cases and debugging
For initialization failures, compare protocol versions and capability negotiation. For missing tools, inspect server registration, transport startup, and client discovery logs. For schema errors, compare actual input against JSON Schema and SDK expectations. For hangs, inspect framing, stdio contamination, timeouts, and cancellation. Keep stdio protocol output free of debug text when using stdio transport.

## Quality checks and deliverables
Deliver capability inventory, schemas, transport/configuration instructions, required permissions, compatibility notes, and test evidence. Check that invalid input fails safely, output size is bounded, and each tool's side effects are stated.

## References
- MCP documentation: https://modelcontextprotocol.io/docs
- MCP specification: https://spec.modelcontextprotocol.io/
- MCP TypeScript SDK: https://github.com/modelcontextprotocol/typescript-sdk
- MCP Python SDK: https://github.com/modelcontextprotocol/python-sdk
