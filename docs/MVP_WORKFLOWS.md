# MVP Workflows

## Purpose

This document is the operational source of truth for MVP scope:

- what end users need to accomplish
- how they move through the product
- which API capabilities back each workflow
- which wireframe screens represent each step

Use this document to keep implementation grounded in real user outcomes and avoid premature platform expansion.

UX simplification guidance for Evaluation + HITL lives in `docs/UX_MVP_EVAL_HITL.md` and should be treated as MVP design input.
Target quality-loop contracts and migration phases are defined in:

- `docs/API_CONTRACTS_QUALITY_LOOP.md`
- `docs/API_MIGRATION_PLAN.md`

## MVP Goal

Ship a usable Prompt Engineering System that lets early users:

1. define a use case and output contract
2. create and run prompt versions
3. evaluate and optimize prompts
4. review weak outputs with HITL feedback

## Primary End User Roles (MVP)

- `Prompt Engineer`: defines use cases, writes prompt versions, runs optimization
- `Reviewer`: inspects weak outputs and submits feedback decisions/corrections
- `Product Owner` (observer): reviews quality trends and approves MVP usefulness

## End-to-End MVP Journey

```mermaid
flowchart TD
    A[Use Case Intake] --> B{Prompt Source}
    B -- Auto-generate --> C[Generate Initial Prompt]
    B -- User-provided --> D[Create Initial Prompt Version]
    C --> E[Prompt Studio Run and Validate]
    D --> E
    E --> F[Quality Gate Run]
    F --> G{Pass Threshold?}
    G -- Yes --> H[Promote Candidate]
    G -- No --> I[Needs Review Queue]
    I --> J[Feedback Events]
    J --> K[Optimize from Feedback]
    K --> L[Inline Prompt Edit Optional]
    L --> F
```

## Seamless Quality Loop UX (No Tab Switching)

User-facing interaction should feel like one continuous screen:

```mermaid
flowchart LR
    A[Select Use Case and Prompt Version] --> B[Run Quality Loop]
    B --> C[Unified Report: Inputs Outputs Scores Evidence]
    C --> D{Meets Promotion Policy?}
    D -- Yes --> E[Promote]
    D -- No --> F[Review Weak Cases]
    F --> G[Submit Feedback]
    G --> H[Feedback-Priority Optimization]
    H --> I[Inline Prompt Edit Optional]
    I --> B
```

## Workflow 1: Use Case Intake and Initial Prompt Bootstrap

### User outcome

Convert natural-language business intent into a reusable prompt baseline.

### Entry criteria

- New use case or domain problem
- No existing prompt spec/version for this use case

### Steps

1. Create use case metadata
2. Create output schema contract
3. Choose prompt source:
   - auto-generate prompt spec + version from workflow API
   - or provide own prompt and create spec/version directly

### API mapping

- `POST /use-cases`
- `POST /output-schemas`
- `POST /workflows/generate-prompt`
- `POST /prompt-specs` (manual path)
- `POST /prompt-versions` (manual path)

### Wireframe mapping

- `docs/wireframes/01-intake-and-setup.html`

## Workflow 2: Prompt Authoring, Execution, and Contract Validation

### User outcome

Create/edit prompt versions and verify runnable outputs respect schema constraints.

### Entry criteria

- Existing `use_case_id`
- Existing `prompt_spec_id` and/or generated baseline

### Steps

1. Create or refine prompt spec
2. Create prompt version (template + variables)
3. Execute prompt run
4. Validate output payload against output schema

### API mapping

- `POST /prompt-specs`
- `POST /prompt-versions`
- `POST /prompt-runs/execute`
- `POST /prompt-versions/{prompt_version_id}/validate-output`

### Wireframe mapping

- `docs/wireframes/02-prompt-studio.html`

## Workflow 3: Evaluate and Optimize

### User outcome

Measure quality and promote better candidates with explicit guardrails.

### Entry criteria

- Prompt version available for testing
- Eval suite configured for use case

### Steps

1. Create eval suite (cases + metrics)
2. Run evaluation on selected prompt version
3. Inspect evaluation results
4. Run optimization workflow
5. Optionally edit optimized prompt inline and save as new version
6. Accept promoted version if threshold passed

### API mapping

- `POST /eval-suites`
- `POST /evaluations/run`
- `GET /evaluations/{evaluation_run_id}/results`
- `POST /workflows/optimize-prompt`

### Wireframe mapping

- `docs/wireframes/03-quality-gate-flow.html`

### UX simplification note

For MVP usability, Workflow 3 and Workflow 4 should be presented as one user-facing stage: `Quality Gate`.
The backend API boundaries remain unchanged; only UI abstraction is simplified.

### Target API mapping (quality-loop contracts)

- `POST /quality/runs`
- `GET /quality/runs/{quality_run_id}`
- `POST /quality/runs/{quality_run_id}/optimize`

## Workflow 4: HITL Review and Feedback-Driven Optimization

### User outcome

Capture reviewer judgment for weak outputs and feed it into prompt improvement loop.

### Entry criteria

- Evaluation generated low-score runs
- Review queue has items below threshold

### Steps

1. Pull review queue
2. Reviewer marks decision/rating/correction
3. Persist feedback event
4. Run optimize-from-feedback workflow
5. Re-evaluate candidate quality

### API mapping

- `GET /hitl/review-queue`
- `POST /feedback-events`
- `POST /hitl/optimize-from-feedback`
- `POST /evaluations/run` (re-check quality)

### Wireframe mapping

- `docs/wireframes/03-quality-gate-flow.html`
- `docs/wireframes/04-promotion-and-hand-off.html`

### UX simplification note

In UI, this workflow should be an in-stage tab inside `Quality Gate` (`Needs Human Review`) rather than a separate top-level experience.

### Target API mapping (quality-loop contracts)

- `POST /quality/runs/{quality_run_id}/reviews`
- `POST /quality/runs/{quality_run_id}/optimize`
- `POST /quality/runs/{quality_run_id}/promote`

## Sequence: HITL Closed Loop (MVP)

```mermaid
sequenceDiagram
    participant R as Reviewer
    participant UI as Wireframe UI
    participant API as FastAPI
    participant DB as PostgreSQL
    participant WF as LangGraph Workflows

    R->>UI: Open HITL queue
    UI->>API: GET /hitl/review-queue
    API->>DB: Query low-score unreviewed runs
    DB-->>API: queue items
    API-->>UI: queue response
    R->>UI: Submit decision + correction
    UI->>API: POST /feedback-events
    API->>DB: Insert feedback_events row
    DB-->>API: feedback id
    API-->>UI: created
    R->>UI: Trigger optimize from feedback
    UI->>API: POST /hitl/optimize-from-feedback
    API->>WF: run optimize graph
    WF->>DB: read feedback + eval context
    WF-->>API: best candidate + promotion signal
    API-->>UI: optimization result
```

## Sequence: Quality Loop Run (Target)

```mermaid
sequenceDiagram
    participant U as User
    participant UI as React SPA
    participant API as FastAPI Quality APIs
    participant S as Application Services
    participant DB as PostgreSQL
    participant LLM as Runtime Models

    U->>UI: Run Quality Loop
    UI->>API: POST /quality/runs
    API->>S: resolve directive + input set + prompt version
    S->>LLM: execute prompt for each scenario input
    S->>S: score outputs using deterministic + llm_judge metrics
    S->>DB: persist run + case results
    API-->>UI: quality_run_id + summary + recommendation
    UI->>API: GET /quality/runs/{id}
    API-->>UI: unified report with inputs, outputs, metric evidence
```

## Sequence: Feedback-Priority Optimization (Target)

```mermaid
sequenceDiagram
    participant U as User
    participant UI as React SPA
    participant API as FastAPI Quality APIs
    participant S as Optimization Planner
    participant DB as PostgreSQL
    participant LLM as Runtime Models

    U->>UI: Submit review decisions
    UI->>API: POST /quality/runs/{id}/reviews
    API->>DB: persist feedback
    API-->>UI: saved_count
    U->>UI: Run optimize
    UI->>API: POST /quality/runs/{id}/optimize
    API->>S: build failure profile + feedback-priority strategy plan
    S->>LLM: generate targeted candidate prompts
    S->>LLM: evaluate candidates on same scenarios
    S->>DB: persist candidate versions + scores
    API-->>UI: best candidate + strategy explanations + recommendation
```

## MVP Scope Boundaries (Explicitly Out of Scope)

- multi-tenant org/workspace models
- enterprise auth/RBAC
- advanced experiment allocation (bandits)
- autonomous agent orchestration without human gate
- deep analytics dashboards

These are valid future roadmap items, but not required for first end-user feedback cycle.

## Definition of Done for MVP Workflow Alignment

- every implemented endpoint is mapped to at least one MVP workflow
- every workflow has an associated UI screen (wireframe or app page)
- happy-path demo can run from step 1 through step 4 in sequence
- at least one feedback loop (evaluation or HITL) materially changes prompt version selection
- evaluation results are explainable to a non-technical user (what/why/how measured)
