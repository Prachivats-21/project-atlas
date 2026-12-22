# Contributing

Project Atlas is currently in **Milestone 0** (architecture, ADRs, roadmap, and reusable skills — no implementation code yet).

## Branches and Commits

- Create a short-lived branch for changes rather than committing directly to `main` when collaborating.
- Keep commits small, focused, and written with clear Conventional Commit-style prefixes (e.g., `docs:`, `chore:`, `feat:`, `fix:`, `test:`).
- Open a pull request using the repository template.

## Architecture and Decisions

- Record consequential design decisions as ADRs in `docs/adr/` using the existing format.
- Mark new ADRs as **Proposed** until explicitly approved; never silently convert proposals to **Accepted**.
- Respect layer boundaries documented in [docs/architecture.md](docs/architecture.md):
  - `intelligence/` must not depend directly on macOS-specific or Linux-specific APIs.
  - Do not implement `operating-system/` components until the prerequisite learning concepts are understood.

## Scope and Hygiene

- Never commit secrets, tokens, `.env` files, or private data.
- Keep `.agents/skills/` reusable and project-agnostic.
- CI checks will be introduced once executable code exists in the repository.
