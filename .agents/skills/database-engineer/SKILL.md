---
name: database-engineer
description: Design, implement, migrate, and troubleshoot relational and document database schemas, queries, transactions, and indexes. Use for persistence engineering; application handlers and overall architecture remain separate.
---
# Database Engineer

Make persistence correct, secure, observable, and maintainable for the workload.

## Workflow
1. Inspect database engine/version, current schema, migration tooling, data volume, access patterns, and backup/restore practices.
2. Define entities, ownership, constraints, transaction boundaries, consistency expectations, and retention needs.
3. Design indexes from real query patterns; inspect query plans and measure before adding complexity.
4. Write forward migrations with explicit compatibility/rollout steps; consider locking, backfill, rollback, and old/new application coexistence.
5. Use parameterized queries, least-privilege roles, connection pooling, bounded timeouts, and tested restore procedures.

## Decision rules
- Preserve data integrity in database constraints as well as application validation.
- Choose normalization and denormalization based on access patterns and update semantics.
- Avoid destructive schema/data operations without explicit authorization and verified backup/recovery plan.
- Keep credentials out of code; encrypt transport and protect sensitive data at rest as supported.
- For PostgreSQL vector search, confirm extension/version, dimensions, distance operator, index tradeoffs, and filtering behavior.

## Failure cases and debugging
For slow queries inspect `EXPLAIN`/`EXPLAIN ANALYZE` carefully, indexes, cardinality estimates, lock waits, and connection saturation. For migration failures inspect transaction behavior, lock duration, constraints, and partially applied state. For pool exhaustion inspect leaks, long transactions, and concurrency. For replication/staleness issues confirm read routing and consistency guarantees.

## Quality checks and deliverables
Deliver schema/migration, query rationale, indexes and constraints, backup/rollback approach, access-control notes, and validation evidence. Confirm migrations are repeatable as designed, data invariants hold, query plans match expectations, and restore is operationally documented.

## References
- PostgreSQL documentation: https://www.postgresql.org/docs/
- PostgreSQL EXPLAIN: https://www.postgresql.org/docs/current/using-explain.html
- PostgreSQL security: https://www.postgresql.org/docs/current/client-authentication.html
- SQLite documentation: https://www.sqlite.org/docs.html
- MongoDB manual: https://www.mongodb.com/docs/manual/
- pgvector: https://github.com/pgvector/pgvector
