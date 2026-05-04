# Implementation Notes — RBAC fork

This file captures the trade-offs made while adding RBAC, and what a
follow-up iteration would tackle. The high-level design rationale
lives in [`docs/adr/`](./docs/adr/); this document is the
implementer's-eye view of *why the diff looks the way it does*.

## What changed

- New `Role` and `Permission` enums + `ROLE_PERMISSIONS` map in
  `backend/app/core/permissions.py`. Mirrored in
  `frontend/src/lib/permissions.tsx`.
- `User.is_superuser: bool` is replaced by `User.role: Role`. The
  Alembic migration backfills `role=admin` for any pre-existing
  superuser before dropping the old column.
- `get_current_active_superuser` is **removed**. All its callsites
  (`users.py` × 5, `login.py` × 1, `utils.py` × 1) now depend on
  `require_permission(...)`. There is no back-compat alias.
- New `GET /api/v1/metrics/insights` endpoint, gated on
  `metrics.view` and exposed at `/insights` in the React app.
- New `<Authorized>` component + `usePermissions()` hook for FE
  gating; sidebar items are filtered by `can(perm)`; `/admin` and
  `/insights` route guards redirect to `/forbidden` on denial.
- New backend test `tests/api/routes/test_authz.py` with a
  parametrized matrix that mirrors the README permission matrix.
- Two ADRs (`docs/adr/001-...`, `docs/adr/002-...`) and this file.

## Trade-offs and known limits

- **403 detail strings preserved.** The existing template tests
  assert exact wording like `"The user doesn't have enough
  privileges"` and `"Super users are not allowed to delete
  themselves"`. The new `require_permission` factory keeps that
  exact phrasing. Cleaner copy is a separate ADR away — when ready,
  update the strings and the matching tests in lockstep.
- **Frontend permission map is hand-mirrored.** `frontend/src/lib/
  permissions.tsx` duplicates the role→permission map from Python.
  We chose this over codegen because the OpenAPI generator does not
  expose the map and TypeScript type-safety catches drift on every
  build. The backend matrix test (`test_authz.py`) is the canonical
  enforcement layer.
- **Audit log is `logger.info(authz.denied …)`.** Stable key/value
  format, but it is *not* shipped to a structured log sink in this
  fork. A real deployment would route the `authz.*` logger through a
  JSON formatter and emit to the platform's audit stream.
- **`role` is `VARCHAR(20)`, not a Postgres native enum.** See
  [ADR 002](./docs/adr/002-string-column-not-postgres-enum.md).
- **Single role per user.** The test task's wording is
  unambiguously single-role. Moving to multi-role would require a
  `user_roles` join table; the application layer can keep
  `has_permission(user, perm)` as the only call shape.
- **`metrics.view` is the only check on `/metrics/insights`.** The
  endpoint returns aggregate counts, not per-tenant data. Once we
  introduce tenancy, this endpoint needs a workspace filter and
  tenant-scoped permissions, not just a role check.

## Things deliberately out of scope

- **Per-resource permissions** (e.g. "manager can update users
  *they created*"). Today every `users.update.any` holder can
  update every user. The `ROLE_PERMISSIONS` map is intentionally
  flat to keep the surface small.
- **Permission UI in the admin area.** The role select in
  AddUser/EditUser is enough to demonstrate the flow; a richer UI
  (showing the consequent permissions) is straightforward to add
  using `ROLE_PERMISSIONS`.
- **Rate limiting on `/forbidden` redirects.** A real product would
  watch for repeated `authz.denied` from a single user and trigger
  account review.

## Follow-ups, ordered

1. Add a `CHECK (role IN (...))` constraint migration once the role
   list is stable.
2. Route the `app.api.deps` logger through structured JSON.
3. Wire a CODEOWNERS rule so changes to `permissions.py` (backend
   *or* frontend) require a security reviewer.
4. Generate the FE permission map from the BE one (custom OpenAPI
   extension or shared JSON artefact).
