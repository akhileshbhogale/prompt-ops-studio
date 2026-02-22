# Roadmap

## Purpose

This roadmap provides implementation direction and helps contributors pick impactful work items.

Workflow-first planning for MVP is documented in `docs/MVP_WORKFLOWS.md`.

## Current Status

- Foundation in place:
  - FastAPI skeleton and DI
  - Postgres + Flyway baseline
  - Core use-case/prompt/eval/HITL APIs
  - Interactive API-backed wireframes
  - Helm starter chart

## Milestones

## MVP Priority Order (Current)

1. Implement quality-loop contracts in `docs/API_CONTRACTS_QUALITY_LOOP.md`
2. Migrate frontend to seamless quality-loop UX (single-flow interaction)
3. Validate decision confidence with early users and collect failure-driven feedback

Only after the above should contributors expand into non-MVP capabilities.

## M1: Prompt Lifecycle Core

- Add `prompt_specs` and `prompt_versions` service/repository layer
- Implement `generate_prompt_graph` in `workflows/`
- Persist draft and promoted prompt versions
- Add structured output schema contracts

## M2: Quality Loop Contracts

- Add `quality/directives` and `quality/input-sets`
- Add `quality/runs` baseline evaluation endpoint
- Add unified quality report endpoint with per-case evidence

## M3: Feedback-Priority Optimization

- Add `quality/runs/{id}/reviews`
- Add `quality/runs/{id}/optimize` with targeted strategy planner
- Add `quality/runs/{id}/promote`

## M4: Human-in-the-Loop

- Feedback endpoints and labeling taxonomy
- Reviewer workflows and approval states
- Failure-mode tagging and root-cause classes

## M5: OSS and Production Readiness

- API versioning strategy
- Security docs and threat model
- CI pipelines for lint/test/migrations
- Helm hardening and environment profiles
- Legacy endpoint deprecation strategy from `docs/API_MIGRATION_PLAN.md`

## Good First Issues

- Add repository tests with DB fixtures
- Add request IDs and structured logging middleware
- Add `GET /use-cases/{id}` integration tests with real DB
- Add documentation for local Langfuse setup

## Working Agreement

- Prioritize small PRs with tests
- Keep migration scripts additive and reversible when possible
- Avoid breaking API contracts without discussion in issues
