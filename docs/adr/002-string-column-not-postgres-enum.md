# ADR 002 — Store `User.role` as `VARCHAR(20)`, not a Postgres enum

- **Status**: Accepted
- **Date**: 2026-05-04
- **Deciders**: Backend engineering

## Context

The new `role` column on `user` accepts one of three values: `admin`,
`manager`, `member`. Postgres offers two natural representations:

1. A native `CREATE TYPE userrole AS ENUM (...)` column.
2. A `VARCHAR(N)` column whose allowed values are validated by the
   application (`Role` `StrEnum` in
   `backend/app/core/permissions.py`).

## Decision

Use **`VARCHAR(20)`** with application-level validation.

## Consequences

**Positive**

- Adding a new role is a one-line change in Python: extend the `Role`
  enum, list it under the appropriate row of `ROLE_PERMISSIONS`. No
  migration required to add a value.
- Renaming or removing a role is also a single migration: a `UPDATE`
  on the `role` column. Native enums require `ALTER TYPE … RENAME
  VALUE` and removal requires recreating the type — both fragile in
  the face of dependent views, indexes, and stored procedures.
- The Alembic migration is hand-readable (`add_column → backfill →
  drop_column`) without enum-creation/teardown ceremony.
- Tests round-trip the role value as a plain string, matching the
  JSON shape, with no coercion gotchas.
- Cross-database portability remains: SQLite (used in some local
  testing setups) does not have native enums; the application-side
  validation works identically.

**Negative**

- The database itself does not reject `INSERT INTO user (role) VALUES
  ('cat')`. We accept this because:
  - The only writers are the application layer (FastAPI) and Alembic
    migrations, both of which use the `Role` `StrEnum`.
  - SQLAlchemy/SQLModel coerce on the way in via `Field(default=Role.
    MEMBER, max_length=20)`.
  - A regression test (`test_authz.py`) exercises every legal role.

## Mitigations

- The migration sets `server_default = 'member'` so any row inserted
  without a role lands in the safest bucket.
- A future hardening step is a `CHECK (role IN ('admin','manager',
  'member'))` constraint, added in a separate migration once the role
  list is considered stable.

## Alternatives considered

- **Native Postgres enum** — rejected for migration-friction reasons
  above.
- **Many-to-many `user_roles` table** — rejected: the test task is
  explicitly single-role-per-user. We can introduce this later
  without changing the application API, by replacing the `role`
  column with a relationship and keeping `user.role` as a derived
  property.
