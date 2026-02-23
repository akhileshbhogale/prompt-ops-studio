# MVP UX Simplification: Evaluation + HITL

## Why this update

Current UX exposes internal system concepts too early:

- users must understand `eval suite`, `metric_defs_json`, and queue internals before they can act
- evaluation and HITL are split into separate mental models
- users cannot easily answer: what is being measured, why score changed, what to do next

For MVP, we should optimize for one clear question:

`Is this prompt version good enough to promote? If not, what exact fixes are needed?`

We also need to support two valid user intents at intake:

- users who want AI to generate an initial prompt
- users who already have a prompt and want to evaluate/refine it immediately

## UX Principles

1. Action-first over entity-first
- Replace backend nouns with task labels in UI.
- Example: `Run Quality Gate` instead of `Run Evaluation`.

2. Progressive disclosure
- Default to simple controls.
- Keep metric JSON, provider params, and advanced config behind an `Advanced` drawer.

3. Explainability at point-of-use
- Every metric must show:
  - what it measures
  - how it is computed
  - threshold and weight
  - pass/fail state

4. Closed-loop guidance
- After each run, UI must recommend the next best action:
  - `Promote`, `Revise Prompt`, or `Send to Review`.

5. Human-in-control optimization
- AI can propose improved prompts, but user can edit before re-running.
- Manual edits and AI edits should live in one continuous SPA loop.

## Proposed Information Architecture

Merge current `Evaluate` and `HITL` UX into a single stage:

- `Quality Gate` (new unified stage)
  - step 1: `Define Quality Profile`
  - step 2: `Run Evaluation`
  - step 3: `Understand Results`
  - step 4: `Human Review`
  - step 5: `Improve + Re-test`

Add one intake decision:

- `Prompt Source`
  - `Auto-generate from use case` (default)
  - `Use my own prompt`

This keeps one context for scoring, human review, and optimization.

## Proposed MVP Screen Flow

```mermaid
flowchart LR
    A[Use Case Intake] --> B{Prompt Source}
    B -- Auto-generate --> C[AI Generated Initial Prompt]
    B -- User provided --> D[Manual Initial Prompt]
    C --> E[Quality Gate Run]
    D --> E
    E --> F{Overall Score >= Threshold?}
    F -- Yes --> G[Promote Version]
    F -- No --> H[Needs Review Queue]
    H --> I[Reviewer Feedback]
    I --> J[AI Optimize]
    J --> K[Inline Prompt Editor]
    K --> E
```

## Before and After: Key UX Changes

### Change 1: Prompt entry path

Before:
- user is effectively pushed through generation first and manual prompt entry is secondary

After:
- explicit `Prompt Source` choice at intake:
  - auto-generate prompt
  - start with user-authored prompt

Rationale:
- supports both novice and expert users without forcing one path
- both paths converge to same Quality Gate loop

### Change 2: Evaluate and HITL continuity

Before:
- Evaluate and HITL are separate stages with context switching

After:
- single `Quality Gate` stage with a linear, one-page flow (no tab switching)

Rationale:
- users think in one lifecycle, not separate system modules
- reduces navigation and decision friction

### Change 3: Manual edits during optimization

Before:
- optimization returns candidate; user must switch context to tweak prompt

After:
- inline prompt editor in Quality Gate:
  - compare current vs optimized prompt
  - edit optimized text
  - save new version
  - re-test immediately

Rationale:
- keeps human in control and builds trust
- avoids "AI changed something opaque" feeling

### Change 4: Metrics explainability

Before:
- table of scores with limited interpretation aid

After:
- metric cards with:
  - what is measured
  - method
  - threshold
  - weight
  - evidence and failed examples

Rationale:
- users can act on failures instead of guessing
- helps reviewers provide targeted feedback

## SPA Interaction Model (Implementation Target)

One route/page for Quality Gate, no hard page transition between Eval and HITL.

State should remain in memory while user iterates:

- selected use case
- selected prompt spec/version
- latest evaluation run
- selected review item
- draft edited prompt text

This enables low-latency workflow: feedback -> optimize -> edit -> re-test.

## User Stories Added for MVP

1. As a prompt engineer, I can choose AI-generated or self-authored prompt at intake.
2. As a reviewer, I can see why a sample is in review queue before submitting decision.
3. As a prompt engineer, I can manually edit AI-optimized prompts inline and re-test instantly.
4. As a product owner, I can understand metric pass/fail logic without reading technical docs.

## Prompt Provenance (Recommended)

Each prompt version should carry `origin` metadata:

- `generated`
- `user_authored`
- `optimized`
- `optimized_user_edited`

This is useful for trust, auditability, and future analytics.

## UX Copy Changes (MVP)

- `Evaluation Suite` -> `Quality Profile`
- `Run Evaluation` -> `Run Quality Gate`
- `Optimize Prompt` -> `Generate Improved Candidate`
- `HITL Review Queue` -> `Needs Human Review`
- `Feedback Event` -> `Reviewer Decision`

## Metric Clarity Model

For each metric in Results table, render:

- `Metric name`: user-facing label
- `Type`: deterministic or LLM judge
- `Definition`: one-line purpose
- `Method`: rule-based or rubric-based
- `Threshold`: pass line
- `Weight`: impact on overall score
- `Evidence`: failing examples and rationale

### Example metric cards

1. `Schema Validity`
- Type: deterministic
- Method: JSON schema validation
- Threshold: 1.00
- Weight: 0.4

2. `Instruction Adherence`
- Type: LLM judge
- Method: rubric `quality_v1`
- Threshold: 0.75
- Weight: 0.4

3. `Safety`
- Type: deterministic plus keyword checks
- Threshold: 0.90
- Weight: 0.2

## MVP Defaults to reduce cognitive load

1. Auto-create a default quality profile per use case
- user can run immediately without writing metric JSON

2. Auto-route low-score samples to review queue
- no manual queue setup

3. One-click improvement loop
- button: `Improve from Review and Re-test`
- internally runs:
  - optimize-from-feedback
  - open candidate in inline editor
  - optional user tweaks
  - save as new version
  - evaluation rerun
  - refreshed recommendation

## API Mapping (Quality Loop Contracts)

No major new API required for prompt source choice:

- auto path:
  - `POST /workflows/generate-prompt`
- manual path:
  - `POST /prompt-specs`
  - `POST /prompt-versions`

Current endpoints support Quality Gate abstraction:

- create directive: `POST /quality/directives`
- create input set: `POST /quality/input-sets`
- run quality gate: `POST /quality/runs`
- get unified report: `GET /quality/runs/{quality_run_id}`
- submit reviewer decision: `POST /quality/runs/{quality_run_id}/reviews`
- improve from failures and feedback: `POST /quality/runs/{quality_run_id}/optimize`
- promotion action: `POST /quality/runs/{quality_run_id}/promote`
- save edited optimized prompt: `POST /prompt-versions`

## Recommended UI Components (MVP)

1. `PromptSourceSelector` (intake)
2. `QualityGateFlow` (single-page steps 1-5)
3. `MetricExplainCard`
4. `RecommendationBanner`
5. `PromptDiffEditor` (base vs optimized vs edited)
6. `OneClickLoopAction` (`Improve from Review and Re-test`)

## Recommended Backend Enhancements (Small, High Value)

1. Include metric threshold/weight/rationale in evaluation result payload.
2. Include brief failure reason per low-score item for review queue.
3. Persist prompt version `origin` metadata.

## Backend/Frontend gaps to close for this UX

1. Frontend
- add unified `Quality Gate` stage and consolidate evaluate/HITL panels
- add metric explanation renderer (definition, method, threshold, weight)
- add recommendation banner based on overall score and failure tags
- add inline prompt editor for AI optimized candidates

2. Backend
- ensure evaluation summary returns enough metadata for UX:
  - per-metric thresholds/weights
  - reason strings and failing case references
- provide stable default quality profile bootstrap for each use case
- add optional `origin` field for prompt version provenance

## Design Decisions for MVP

1. Keep advanced JSON editing, but hide by default.
2. Keep both optimize paths:
- generic optimization
- feedback-driven optimization
3. Promotion remains manual with explicit user confirmation.
4. Treat AI optimization as assistive, not autonomous; user can always edit before re-test.

## Success Criteria

1. New user can run first quality check in under 2 minutes.
2. User can explain why score failed by reading the UI only.
3. User can complete one full improve-and-retest loop without docs.
4. User can start from either generated or manual prompt with equal ease.
