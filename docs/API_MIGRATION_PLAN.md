# API Migration Plan: Current Endpoints -> Quality Loop Contracts

## Purpose

Migrate from the current endpoint set to the target quality-loop contracts with minimal risk, backward compatibility during transition, and clear contributor milestones.

## Current State Summary

Current public endpoints are low-level and spread across resources:

- `use-cases`, `output-schemas`
- `prompt-specs`, `prompt-versions`, `prompt-runs`
- `eval-suites`, `evaluations`
- `feedback-events`, `hitl`
- `workflows`

These are useful for internal control, but impose orchestration complexity on frontend UX.

## Target State Summary

Target user-facing contracts are defined in `docs/API_CONTRACTS_QUALITY_LOOP.md` and center around:

- directives
- input sets
- quality runs
- reviews
- optimization
- promotion

## Migration Strategy

Current backend progress snapshot:

- Completed:
  - additive `quality/*` APIs are available
  - directives and input sets are persisted in dedicated tables (`quality_directives`, `quality_input_sets`)
  - quality run summary/report now persist in dedicated tables (`quality_runs`, `quality_run_case_results`)
  - quality optimization attempts now persist in dedicated table (`quality_optimization_runs`)
- In progress:
  - optimization still uses shared legacy evaluation services internally (API surface is new, orchestration is transitional)
- Not started:
  - legacy endpoint removal and DB cleanup of old eval-focused UX pathways

### Phase 0: Documentation and Alignment (done first)

1. Publish product vision.
2. Publish target contracts and migration plan.
3. Freeze ad-hoc frontend API expansion on legacy endpoints.

Exit criteria:
- contributors have one source of truth for target API design.

### Phase 1: Additive API Introduction (no breaking changes)

Add new APIs without removing existing ones:

- `POST /quality/directives`
- `POST /quality/input-sets`
- `POST /quality/runs`
- `GET /quality/runs/{id}`
- `POST /quality/runs/{id}/reviews`
- `POST /quality/runs/{id}/optimize`
- `POST /quality/runs/{id}/promote`

Implementation note:
- New APIs should orchestrate existing services internally (`evaluation_service`, `hitl_service`, `prompt_workflow_service`) where possible.

Exit criteria:
- end-to-end quality loop can run entirely on new APIs.

Status:
- done (API surface implemented)

### Phase 2: Dual-Path Frontend Integration

1. Build adapter layer in frontend:
- `qualityApi.ts` for new contracts
- keep legacy `api.ts` temporarily

2. Migrate UI paths:
- evaluation panel -> `quality/runs`
- review panel -> `quality/runs/{id}/reviews`
- optimize panel -> `quality/runs/{id}/optimize`

3. Keep feature flags:
- `USE_QUALITY_LOOP_API=true/false`

Exit criteria:
- seamless quality-loop UX uses only new APIs in default mode.

Status:
- in progress
- completed in this increment:
  - React quality workflow now uses `quality/*` endpoints for run/report/review/optimize/promote
  - legacy endpoints emit deprecation headers for migration visibility

### Phase 3: Optional BFF Stabilization

If frontend orchestration still requires too many calls, add BFF:

- `POST /bff/quality-loop/start`
- `POST /bff/quality-loop/{id}/improve`
- `GET /bff/quality-loop/{id}`

Rules:
- BFF composes domain APIs.
- Domain API remains primary source of truth.

Exit criteria:
- UI achieves single-flow interaction with minimal round trips.

### Phase 4: Legacy Endpoint Deprecation

Deprecate legacy UX-facing endpoints in controlled manner:

Candidate deprecations (UI-only):

- `POST /eval-suites`
- `POST /evaluations/run`
- `GET /evaluations/{id}/results`
- `GET /hitl/review-queue`
- `POST /hitl/optimize-from-feedback`

Keep low-level endpoints for internal tooling if needed.

Deprecation process:

1. Add warning headers and docs notice.
2. Keep compatibility for 1-2 release cycles.
3. Remove only after UI and integration tests pass on new contracts.

Exit criteria:
- default public UX path does not rely on deprecated endpoints.

Status:
- not started

## Endpoint Mapping Table

| Legacy Endpoint | Target Endpoint | Migration Notes |
|---|---|---|
| `POST /eval-suites` | `POST /quality/directives` + `POST /quality/input-sets` | Split policy vs scenario data |
| `POST /evaluations/run` | `POST /quality/runs` | Unified baseline run contract |
| `GET /evaluations/{id}/results` | `GET /quality/runs/{id}` | Unified decision-ready report |
| `GET /hitl/review-queue` | `GET /quality/runs/{id}` and/or BFF queue projection | Queue derived from case-level failures |
| `POST /feedback-events` | `POST /quality/runs/{id}/reviews` | Preserve repository model behind new contract |
| `POST /workflows/optimize-prompt` | `POST /quality/runs/{id}/optimize` | Targeted optimization with feedback priority |
| `PATCH /prompt-versions/{id}/status` | `POST /quality/runs/{id}/promote` | Explicit promotion decision API |

## Data and Schema Migration Notes

1. Additive DB changes first:
- `evaluation_directives`
- `evaluation_input_sets`
- `evaluation_input_cases`
- `quality_runs`
- `quality_run_case_results`
- `quality_optimization_runs`

2. Keep existing `eval_*`, `feedback_events`, `prompt_versions` tables during transition.

3. Add `origin` metadata in prompt versions:
- `generated`
- `user_authored`
- `optimized`
- `optimized_user_edited`

## Testing and Quality Gates

Required before deprecation:

1. Contract tests for all new endpoints.
2. E2E happy path:
- create use case
- bootstrap prompt
- run quality loop
- submit reviews
- optimize
- promote
3. Regression comparison:
- old eval score vs new run score consistency for same inputs.

## Contributor Work Packages

1. Backend contracts + schemas for `quality/*` endpoints.
2. Service orchestration for targeted optimization planner.
3. Frontend `qualityApi.ts` + unified quality loop page.
4. BFF layer (optional).
5. Deprecation notices + docs cleanup.

## Risk Register

1. Risk: duplicate logic across old/new endpoints.
- Mitigation: keep orchestration in shared services, thin route handlers.

2. Risk: score drift between old and new flows.
- Mitigation: replay test fixtures and compare summary deltas.

3. Risk: contributor confusion during dual-path period.
- Mitigation: feature flag docs and clear "target contract" references in README/docs index.

