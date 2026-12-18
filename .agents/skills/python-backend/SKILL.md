---
name: python-backend
description: Design, implement, and troubleshoot Python backend services, APIs, workers, and integrations. Use for Python server-side code; database schema ownership, bot behavior, and system-wide architecture belong to their respective skills.
---
# Python Backend

Build maintainable Python services with explicit contracts, predictable errors, and production-aware behavior.

## Workflow
1. Inspect project instructions, Python version, dependency manager, framework, tests, and existing patterns.
2. Define request/response or job contracts, validation, authentication boundary, and failure behavior.
3. Reuse established dependencies and patterns. Keep handlers thin; isolate domain logic and infrastructure.
4. Add timeouts, bounded retries for safe transient failures, structured logging, and health/readiness behavior appropriate to deployment.
5. Update type hints, docs, and tests when requested or required by the task.

## Decision rules
- Follow the repository's supported Python version and dependency manager; do not install globally.
- Validate untrusted input at boundaries. Avoid logging secrets or sensitive payloads.
- Make side-effecting operations idempotent where feasible. Do not retry non-idempotent writes blindly.
- Use async only when the stack and I/O workload benefit; do not mix sync/async carelessly.
- Keep configuration external and fail clearly on missing required settings.

## Failure cases and debugging
For import/version issues inspect the active environment, lockfile, and interpreter. For API failures inspect status, safe structured logs, request IDs, timeouts, and upstream health. For concurrency issues inspect shared mutable state and cancellation behavior. Check serialization, timezone handling, and transaction scope at service boundaries.

## Quality checks and deliverables
Deliver focused code changes, API/schema notes, configuration requirements, and validation results. Check types/contracts, error paths, resource cleanup, security boundaries, and compatibility with existing callers.

## References
- Python documentation: https://docs.python.org/3/
- FastAPI: https://fastapi.tiangolo.com/
- Django: https://docs.djangoproject.com/
- Flask: https://flask.palletsprojects.com/
- Python Packaging User Guide: https://packaging.python.org/
