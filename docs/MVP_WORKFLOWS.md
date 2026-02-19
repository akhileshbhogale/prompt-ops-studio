# MVP Workflows

## Purpose

This document is the operational source of truth for MVP scope:

- what end users need to accomplish
- how they move through the product
- which API capabilities back each workflow
- which wireframe screens represent each step

Use this document to keep implementation grounded in real user outcomes and avoid premature platform expansion.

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
    A[Use Case Intake] --> B[Generate Initial Prompt]
    B --> C[Prompt Studio Run and Validate]
    C --> D[Evaluation Suite Run]
    D --> E{Pass Threshold?}
    E -- Yes --> F[Promote Candidate]
    E -- No --> G[HITL Review Queue]
    G --> H[Feedback Events]
    H --> I[Optimize from Feedback]
    I --> D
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
3. Generate initial prompt spec + version from workflow API

### API mapping

- `POST /use-cases`
- `POST /output-schemas`
- `POST /workflows/generate-prompt`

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
5. Accept promoted version if threshold passed

### API mapping

- `POST /eval-suites`
- `POST /evaluations/run`
- `GET /evaluations/{evaluation_run_id}/results`
- `POST /workflows/optimize-prompt`

### Wireframe mapping

- `docs/wireframes/03-evaluate-optimize.html`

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

- `docs/wireframes/04-hitl-review.html`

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
