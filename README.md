# Full Stack FastAPI Template — with RBAC

> This fork extends the upstream
> [`fastapi/full-stack-fastapi-template`](https://github.com/fastapi/full-stack-fastapi-template)
> with role-based access control (RBAC). See
> [Role-Based Access Control](#role-based-access-control) below for the
> permission matrix and authorization design.

<a href="https://github.com/fastapi/full-stack-fastapi-template/actions?query=workflow%3A%22Test+Docker+Compose%22" target="_blank"><img src="https://github.com/fastapi/full-stack-fastapi-template/workflows/Test%20Docker%20Compose/badge.svg" alt="Test Docker Compose"></a>
<a href="https://github.com/fastapi/full-stack-fastapi-template/actions?query=workflow%3A%22Test+Backend%22" target="_blank"><img src="https://github.com/fastapi/full-stack-fastapi-template/workflows/Test%20Backend/badge.svg" alt="Test Backend"></a>
<a href="https://coverage-badge.samuelcolvin.workers.dev/redirect/fastapi/full-stack-fastapi-template" target="_blank"><img src="https://coverage-badge.samuelcolvin.workers.dev/fastapi/full-stack-fastapi-template.svg" alt="Coverage"></a>

## Technology Stack and Features

- ⚡ [**FastAPI**](https://fastapi.tiangolo.com) for the Python backend API.
  - 🧰 [SQLModel](https://sqlmodel.tiangolo.com) for the Python SQL database interactions (ORM).
  - 🔍 [Pydantic](https://docs.pydantic.dev), used by FastAPI, for the data validation and settings management.
  - 💾 [PostgreSQL](https://www.postgresql.org) as the SQL database.
- 🚀 [React](https://react.dev) for the frontend.
  - 💃 Using TypeScript, hooks, [Vite](https://vitejs.dev), and other parts of a modern frontend stack.
  - 🎨 [Tailwind CSS](https://tailwindcss.com) and [shadcn/ui](https://ui.shadcn.com) for the frontend components.
  - 🤖 An automatically generated frontend client.
  - 🧪 [Playwright](https://playwright.dev) for End-to-End testing.
  - 🦇 Dark mode support.
- 🐋 [Docker Compose](https://www.docker.com) for development and production.
- 🔒 Secure password hashing by default.
- 🔑 JWT (JSON Web Token) authentication.
- 📫 Email based password recovery.
- 📬 [Mailcatcher](https://mailcatcher.me) for local email testing during development.
- ✅ Tests with [Pytest](https://pytest.org).
- 📞 [Traefik](https://traefik.io) as a reverse proxy / load balancer.
- 🚢 Deployment instructions using Docker Compose, including how to set up a frontend Traefik proxy to handle automatic HTTPS certificates.
- 🏭 CI (continuous integration) and CD (continuous deployment) based on GitHub Actions.

### Dashboard Login

[![API docs](img/login.png)](https://github.com/fastapi/full-stack-fastapi-template)

### Dashboard - Admin

[![API docs](img/dashboard.png)](https://github.com/fastapi/full-stack-fastapi-template)

### Dashboard - Items

[![API docs](img/dashboard-items.png)](https://github.com/fastapi/full-stack-fastapi-template)

### Dashboard - Dark Mode

[![API docs](img/dashboard-dark.png)](https://github.com/fastapi/full-stack-fastapi-template)

### Interactive API Documentation

[![API docs](img/docs.png)](https://github.com/fastapi/full-stack-fastapi-template)

## How To Use It

You can **just fork or clone** this repository and use it as is.

✨ It just works. ✨

### How to Use a Private Repository

If you want to have a private repository, GitHub won't allow you to simply fork it as it doesn't allow changing the visibility of forks.

But you can do the following:

- Create a new GitHub repo, for example `my-full-stack`.
- Clone this repository manually, set the name with the name of the project you want to use, for example `my-full-stack`:

```bash
git clone git@github.com:fastapi/full-stack-fastapi-template.git my-full-stack
```

- Enter into the new directory:

```bash
cd my-full-stack
```

- Set the new origin to your new repository, copy it from the GitHub interface, for example:

```bash
git remote set-url origin git@github.com:octocat/my-full-stack.git
```

- Add this repo as another "remote" to allow you to get updates later:

```bash
git remote add upstream git@github.com:fastapi/full-stack-fastapi-template.git
```

- Push the code to your new repository:

```bash
git push -u origin master
```

### Update From the Original Template

After cloning the repository, and after doing changes, you might want to get the latest changes from this original template.

- Make sure you added the original repository as a remote, you can check it with:

```bash
git remote -v

origin    git@github.com:octocat/my-full-stack.git (fetch)
origin    git@github.com:octocat/my-full-stack.git (push)
upstream    git@github.com:fastapi/full-stack-fastapi-template.git (fetch)
upstream    git@github.com:fastapi/full-stack-fastapi-template.git (push)
```

- Pull the latest changes without merging:

```bash
git pull --no-commit upstream master
```

This will download the latest changes from this template without committing them, that way you can check everything is right before committing.

- If there are conflicts, solve them in your editor.

- Once you are done, commit the changes:

```bash
git merge --continue
```

### Configure

You can then update configs in the `.env` files to customize your configurations.

Before deploying it, make sure you change at least the values for:

- `SECRET_KEY`
- `FIRST_SUPERUSER_PASSWORD`
- `POSTGRES_PASSWORD`

You can (and should) pass these as environment variables from secrets.

Read the [deployment.md](./deployment.md) docs for more details.

### Generate Secret Keys

Some environment variables in the `.env` file have a default value of `changethis`.

You have to change them with a secret key, to generate secret keys you can run the following command:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Copy the content and use that as password / secret key. And run that again to generate another secure key.

## How To Use It - Alternative With Copier

This repository also supports generating a new project using [Copier](https://copier.readthedocs.io).

It will copy all the files, ask you configuration questions, and update the `.env` files with your answers.

### Install Copier

You can install Copier with:

```bash
pip install copier
```

Or better, if you have [`pipx`](https://pipx.pypa.io/), you can run it with:

```bash
pipx install copier
```

**Note**: If you have `pipx`, installing copier is optional, you could run it directly.

### Generate a Project With Copier

Decide a name for your new project's directory, you will use it below. For example, `my-awesome-project`.

Go to the directory that will be the parent of your project, and run the command with your project's name:

```bash
copier copy https://github.com/fastapi/full-stack-fastapi-template my-awesome-project --trust
```

If you have `pipx` and you didn't install `copier`, you can run it directly:

```bash
pipx run copier copy https://github.com/fastapi/full-stack-fastapi-template my-awesome-project --trust
```

**Note** the `--trust` option is necessary to be able to execute a [post-creation script](https://github.com/fastapi/full-stack-fastapi-template/blob/master/.copier/update_dotenv.py) that updates your `.env` files.

### Input Variables

Copier will ask you for some data, you might want to have at hand before generating the project.

But don't worry, you can just update any of that in the `.env` files afterwards.

The input variables, with their default values (some auto generated) are:

- `project_name`: (default: `"FastAPI Project"`) The name of the project, shown to API users (in .env).
- `stack_name`: (default: `"fastapi-project"`) The name of the stack used for Docker Compose labels and project name (no spaces, no periods) (in .env).
- `secret_key`: (default: `"changethis"`) The secret key for the project, used for security, stored in .env, you can generate one with the method above.
- `first_superuser`: (default: `"admin@example.com"`) The email of the first superuser (in .env).
- `first_superuser_password`: (default: `"changethis"`) The password of the first superuser (in .env).
- `smtp_host`: (default: "") The SMTP server host to send emails, you can set it later in .env.
- `smtp_user`: (default: "") The SMTP server user to send emails, you can set it later in .env.
- `smtp_password`: (default: "") The SMTP server password to send emails, you can set it later in .env.
- `emails_from_email`: (default: `"info@example.com"`) The email account to send emails from, you can set it later in .env.
- `postgres_password`: (default: `"changethis"`) The password for the PostgreSQL database, stored in .env, you can generate one with the method above.
- `sentry_dsn`: (default: "") The DSN for Sentry, if you are using it, you can set it later in .env.

## Backend Development

Backend docs: [backend/README.md](./backend/README.md).

## Frontend Development

Frontend docs: [frontend/README.md](./frontend/README.md).

## Deployment

Deployment docs: [deployment.md](./deployment.md).

## Development

General development docs: [development.md](./development.md).

This includes using Docker Compose, custom local domains, `.env` configurations, etc.

## Release Notes

Check the file [release-notes.md](./release-notes.md).

## Role-Based Access Control

This fork replaces the upstream `is_superuser` boolean with three roles —
`admin`, `manager`, `member` — and a small permission catalogue. Routes
depend on permissions, not roles, so adding a new role is a one-line
change in `backend/app/core/permissions.py`.

### Permission matrix

| Surface                              | Permission              | Admin | Manager | Member |
| ------------------------------------ | ----------------------- | :---: | :-----: | :----: |
| `GET /api/v1/users/`                 | `users.list`            |   ✅   |    ✅    |   ❌    |
| `POST /api/v1/users/`                | `users.create`          |   ✅   |    ❌    |   ❌    |
| `GET /api/v1/users/{id}` (other)     | `users.read.any`        |   ✅   |    ✅    |   ❌    |
| `PATCH /api/v1/users/{id}`           | `users.update.any`      |   ✅   |    ❌    |   ❌    |
| `DELETE /api/v1/users/{id}`          | `users.delete.any`      |   ✅   |    ❌    |   ❌    |
| `GET /api/v1/metrics/insights`       | `metrics.view`          |   ✅   |    ✅    |   ❌    |
| `GET /api/v1/users/me`               | `profile.read.own`      |   ✅   |    ✅    |   ✅    |
| `PATCH /api/v1/users/me`             | `profile.update.own`    |   ✅   |    ✅    |   ✅    |

The matrix above is enforced end-to-end by
`backend/tests/api/routes/test_authz.py`, which runs every cell as a
parametrized test case.

### Authorization approach

**Single source of truth.** Roles, permissions, and the role→permission
map all live in `backend/app/core/permissions.py`. Route handlers
declare what permission they need, never which role can call them.
Adding a permission means adding one entry to `Permission` and listing
it under each role in `ROLE_PERMISSIONS`. Adding a role is a one-line
addition to the same map.

**Routes depend on permissions.** Endpoints are protected by a
`require_permission(perm)` FastAPI dependency factory in
`backend/app/api/deps.py`. The dependency reads the JWT-authenticated
user, checks `has_permission(user.role, perm)`, and returns `403` with
a structured `authz.denied` log entry on rejection. The detail string
matches the upstream wording so the existing error-string assertions in
`test_users.py` stay green.

**Frontend mirrors the backend.** `frontend/src/lib/permissions.tsx`
hand-mirrors the role→permission map; the `usePermissions()` hook and
`<Authorized>` component drive sidebar filtering and dialog gating.
The frontend check is **defence in depth only** — every protected
route is also enforced by the backend, so a tampered client cannot
escalate privileges.

### Request flow

```mermaid
sequenceDiagram
  participant FE as React (TanStack Router)
  participant API as FastAPI
  participant DB as Postgres

  FE->>API: GET /api/v1/users/<br/>Authorization: Bearer <jwt>
  API->>API: get_current_user(jwt) → User
  API->>API: require_permission(USERS_LIST)<br/>has_permission(user.role, USERS_LIST)?
  alt granted
    API->>DB: SELECT * FROM "user"
    DB-->>API: rows
    API-->>FE: 200 UsersPublic
  else denied
    API->>API: log "authz.denied"
    API-->>FE: 403 { detail: "..." }
    FE->>FE: redirect → /forbidden
  end
```

### Seeded users

The `init_db` step provisions one user per role on first boot,
controlled by environment variables (defaults shown):

```env
FIRST_SUPERUSER=admin@example.com
FIRST_SUPERUSER_PASSWORD=changethis
FIRST_MANAGER=manager@example.com
FIRST_MANAGER_PASSWORD=changethis
FIRST_MEMBER=member@example.com
FIRST_MEMBER_PASSWORD=changethis
```

The seeding is idempotent — re-running `init_db` against a populated
database is a no-op.

### Developer UX

Boot the full stack (frontend + backend + Postgres + Mailcatcher):

```bash
docker compose watch
```

Apply the database migration that adds the `role` column:

```bash
docker compose exec backend alembic upgrade head
```

Run the backend test suite, which includes the new authorization
matrix in `tests/api/routes/test_authz.py`:

```bash
docker compose exec backend bash scripts/tests-start.sh
```

Regenerate the typed frontend client after backend schema changes:

```bash
cd frontend && bash scripts/generate-client.sh
```

For more on the design decisions, see:

- [`docs/adr/001-permission-based-rbac.md`](./docs/adr/001-permission-based-rbac.md)
- [`docs/adr/002-string-column-not-postgres-enum.md`](./docs/adr/002-string-column-not-postgres-enum.md)
- [`NOTES.md`](./NOTES.md) — implementation trade-offs and follow-ups
- [`docs/ai-conversations/`](./docs/ai-conversations/) — cleaned transcripts of the AI tool conversations that produced this PR

## License

The Full Stack FastAPI Template is licensed under the terms of the MIT license.
