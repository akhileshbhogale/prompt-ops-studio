# Contributing Guide

Thanks for contributing.

## Before You Start

- Open an issue describing the change (bug, feature, design proposal).
- For larger changes, propose scope first to align on approach.

## Local Setup

1. Create env file:

```bash
cp .env.example .env
```

2. Start stack:

```bash
docker compose up --build
```

3. Run checks:

```bash
make lint
make test
```

## Branch and Commit Conventions

- Branch naming:
  - `feat/<short-description>`
  - `fix/<short-description>`
  - `docs/<short-description>`
- Commit style:
  - Conventional commits preferred, e.g.:
    - `feat(api): add prompt spec create endpoint`
    - `fix(db): handle null constraints_json`
    - `docs(architecture): clarify workflow boundaries`

## Code Standards

- Keep layers separated:
  - `domain`: pure business concepts
  - `application/services`: orchestration and use cases
  - `interfaces`: API schemas/routes/deps
  - `infrastructure/repositories`: ORM-backed repository implementations
  - `infrastructure/adapters`: external model and judge adapters
  - `infrastructure/observability`: telemetry integrations (Langfuse, etc.)
- Use dependency injection via `Depends(...)` in API layer.
- Add type hints and keep mypy clean.
- Prefer small, focused functions and explicit interfaces.

## Database Changes

- Use Flyway migrations in `flyway/sql`.
- Migration naming:
  - `V<number>__<description>.sql`
- Never rewrite an existing applied migration.
- Add follow-up migrations for schema changes.

## Pull Request Checklist

- [ ] Issue linked or context provided
- [ ] Tests added/updated
- [ ] Lint and type checks pass
- [ ] Migration included for schema changes
- [ ] Docs updated (`README.md` and/or `docs/`)

GitHub templates are available in `.github/` for issue filing and PR submissions.

## Documentation Expectations

- Keep docs task-oriented and concise.
- Update `docs/ARCHITECTURE.md` for architectural changes.
- Update `docs/ROADMAP.md` when priorities or milestones shift.
