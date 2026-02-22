# Architecture

## Scope

This document describes the current architecture and near-term target architecture for contributors.

For MVP user-facing flow and scope boundaries, use `docs/MVP_WORKFLOWS.md` as the primary execution guide.
For target contracts and migration, see:

- `docs/API_CONTRACTS_QUALITY_LOOP.md`
- `docs/API_MIGRATION_PLAN.md`

## Architectural Style

- Layered monolith (current)
- Clear boundaries: `domain`, `application`, `interfaces`, `infrastructure`, `workflows`
- Dependency inversion at repository/service boundaries
- Canonical package organization:
  - `application/services`: business services
  - `infrastructure/adapters`: model/judge integrations
  - `infrastructure/observability`: telemetry integration hooks

## System Overview

```text
[React Frontend/UI/CLI]
     |
     v
[FastAPI Interfaces (Domain APIs)]
     |
     v
[Application Services]
     |
     +-----------------------------------+
     |                                   |
     v                                   v
[Quality Loop Orchestration]        [Repositories]
     |                                   |
     v                                   v
[LangGraph Workflows + Strategy Planner] [PostgreSQL]
     |
     v
[Langfuse Tracing]
```

Optional UX composition layer:

```text
[React SPA] -> [BFF (REST/GraphQL optional)] -> [FastAPI Domain APIs]
```

## Runtime Components

- Frontend app (React + Vite): intake/workspace UX and API-backed workflows
- API app: request handling, validation, DI wiring
- Services: use-case orchestration and business rules
- Quality loop services: directive resolution, scenario execution, scoring, optimization planning
- Repositories: persistence abstraction + SQLAlchemy implementations
- Workflow layer: LangGraph graphs for generation/evaluation/optimization
- Observability: Langfuse traces + app metrics (planned expansion)

## Data and Persistence

- DB: PostgreSQL
- Migrations: Flyway (`flyway/sql`)
- Current baseline tables:
  - `use_cases`
  - `prompt_specs`
  - `prompt_versions`
  - `model_runs`
  - `eval_suites`
  - `eval_results`
  - `experiments`
  - `feedback_events`

Target additive tables for quality-loop model:

- `evaluation_directives`
- `evaluation_input_sets`
- `evaluation_input_cases`
- `quality_runs`
- `quality_run_case_results`
- optional `optimization_runs`

## API Principles (Current)

- Unversioned REST during prototype stage
- Pydantic request/response schemas
- Dependency injection with FastAPI `Depends`

Future:

- Introduce `/api/v1` once external integrations stabilize
- Keep domain APIs single-responsibility and composable
- Use optional BFF only for UX orchestration, not domain logic ownership

## Design Decisions

- Chosen for prototype velocity:
  - In-process LangGraph runtime
  - SQLAlchemy ORM + repository pattern
  - Helm chart with optional embedded Postgres for dev speed
- Chosen for production alignment:
  - PostgreSQL from day one
  - SQL-first migrations via Flyway

## Quality and Guardrails

- Static checks: Ruff, mypy
- Tests: Pytest
- Runtime checks: health endpoints, migration-first startup model

## Deployment Topologies

1. Local dev:
- Docker Compose with `postgres`, `flyway`, `backend`, `frontend`

2. Kubernetes:
- Helm deployments for backend API and frontend web app
- Optional Postgres dependency for sandbox/dev
- External managed Postgres preferred for shared/prod environments
