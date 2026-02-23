# UI/UX Contributing Guide

## Purpose

This guide helps UI/UX contributors improve the product with clear context on:

- current UX state
- target UX vision
- design principles
- high-priority contribution areas

The product is evaluation-first. UI decisions should improve user confidence in evaluation and optimization outcomes.

## Current UX State

Current frontend has functional API wiring, but UX still has friction:

1. Users see too many low-level concepts too early (`spec`, `version`, `suite`, `run` IDs).
2. Evaluation and optimization are understandable only with backend context.
3. Review queue semantics are not obvious to first-time users.
4. Metric scoring is visible, but rationale and evidence are not consistently clear.
5. User journey requires too many interactions compared to a true seamless loop.

## Target UX Vision

From user perspective, evaluation and optimization should feel like one continuous workflow:

```mermaid
flowchart LR
    A[Describe Use Case] --> B[Create or Select Prompt Version]
    B --> C[Run Quality Loop]
    C --> D[Unified Report]
    D --> E{Promotion Policy Passes?}
    E -- Yes --> F[Promote]
    E -- No --> G[Review Weak Cases]
    G --> H[Submit Feedback]
    H --> I[Feedback-Priority Optimization]
    I --> J[Inline Prompt Edit Optional]
    J --> C
```

## UX Principles

1. Explainability over aesthetics-only
- Users must understand what failed, why it failed, and how to fix it.

2. Action-first language
- Prefer user tasks over internal object names.
- Example: `Run Quality Loop` over `Run Evaluation`.

3. Progressive disclosure
- Advanced controls should exist, but basic flow should remain simple.

4. Human-in-control
- AI suggests changes; user can edit and decide promotion.

5. Evidence-driven decisions
- Show scenario inputs, outputs, metric scores, thresholds, and failure evidence together.

## Primary Personas

1. Prompt Engineer
- Wants rapid iterate-and-test loop with trustworthy metrics.

2. Reviewer
- Needs clear weak-case context and simple feedback actions.

3. Product Owner
- Needs policy-level confidence signal for promotion readiness.

## Screen Architecture (Target)

Single-page quality flow with minimal hard context switching:

1. Intake
- use case description
- prompt source selection (`auto` or `manual`)

2. Quality Loop
- run
- report
- review
- optimize and re-test

3. Promotion
- explicit final decision with rationale

## Interaction Contracts (UX-facing)

UI should treat these as the primary interaction points:

- create/select directive
- create/select input set
- run quality loop
- inspect unified report
- submit reviews
- optimize with feedback priority
- promote candidate

Domain API contracts are defined in `docs/API_CONTRACTS_QUALITY_LOOP.md`.

## What Good Contributions Look Like

1. Reduce clicks and context switches in quality loop.
2. Replace backend nouns with decision-oriented language.
3. Improve metric explainability cards and failure evidence display.
4. Improve scenario coverage visibility (`normal`, `prompt_injection`, `noisy`, `misleading`, `harmful`).
5. Preserve clear mapping from UI actions to API outcomes.

## Anti-Patterns to Avoid

1. Designing around backend IDs instead of user goals.
2. Adding dense controls without defaults and guidance.
3. Hiding failure causes behind generic scores.
4. Introducing visual complexity without improving decision clarity.

## Current High-Priority UX Work

1. Intake redesign
- Add first-class freeform use-case description.

2. Unified quality report
- Inputs, outputs, metrics, evidence in one coherent view.

3. Feedback-prompt linkage
- Make it explicit which feedback changed which candidate prompt.

4. Inline edit and re-test loop
- Reduce steps between optimization and next evaluation run.

5. Recommendation clarity
- Clear policy-aware next action (`promote`, `revise`, `review_required`).

## Suggested Deliverables for UX Contributors

1. Updated target wireframes in `docs/wireframes/` (do not remove classic references).
2. UX copy improvements and naming consistency proposal.
3. Component-level interaction spec for frontend implementation.
4. Lightweight usability checklist for PR reviews.

## PR Checklist (UI/UX)

1. Does this change reduce cognitive load?
2. Does it improve confidence in evaluation/optimization outcomes?
3. Can first-time users understand why a prompt passed/failed?
4. Does it reduce unnecessary navigation/tab switching?
5. Is terminology consistent with product vision docs?

## Related Docs

- `docs/PRODUCT_VISION.md`
- `docs/MVP_WORKFLOWS.md`
- `docs/UX_MVP_EVAL_HITL.md`
- `docs/API_CONTRACTS_QUALITY_LOOP.md`
- `docs/API_MIGRATION_PLAN.md`
