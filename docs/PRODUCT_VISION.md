# Product Vision

## Core Thesis

This product is an evaluation-and-optimization system for prompts.

Everything else (workspace pages, wireframes, navigation, reporting views) is a means to support one core user outcome:

`help users make high-confidence prompt decisions through rigorous evaluation and targeted optimization.`

## Non-Negotiable Product Principles

1. Evaluation quality over feature breadth
- If an endpoint or UI interaction does not improve evaluation rigor, optimization quality, or decision confidence, it is lower priority.

2. Explainability first
- Every score must be explainable:
  - what was evaluated
  - how it was evaluated
  - which threshold was used
  - why it passed/failed

3. Human-in-control optimization
- AI proposes candidates.
- Human feedback has higher priority than automated mutation heuristics.
- Promotion remains explicit and auditable.

4. Scenario coverage, not single-score illusion
- Prompt quality is measured across scenario classes:
  - `normal`
  - `prompt_injection`
  - `noisy`
  - `misleading`
  - `harmful`

5. One responsibility per API, low API surface area
- Domain APIs stay focused and composable.
- Optional BFF can provide one-screen orchestration for seamless UX.

## MVP Product Outcomes

For a given use case, users should be able to:

1. define or import a prompt baseline (generated or user-authored)
2. run scenario-based quality evaluation with clear metrics
3. inspect unified reports of inputs, outputs, and metric-level evidence
4. submit feedback on weak cases
5. run targeted optimization where feedback is prioritized
6. re-evaluate and promote only when policy thresholds pass

## What “Good” Looks Like for MVP

1. Decision confidence
- users can justify promotion/rejection with evidence from reports

2. Reproducibility
- same directive + input set + prompt version produces comparable results

3. Actionable failures
- weak outputs are mapped to concrete failure modes and optimization strategies

4. Closed loop speed
- evaluate -> review -> optimize -> re-test can be completed in one streamlined flow

## Guiding UX Model

From user perspective, evaluation and optimization are one continuous workflow:

```mermaid
flowchart LR
    A[Select Prompt Version] --> B[Run Quality Loop]
    B --> C[Unified Report]
    C --> D{Pass Policy?}
    D -- Yes --> E[Promote]
    D -- No --> F[Review Weak Cases]
    F --> G[Feedback-Priority Optimization]
    G --> H[Inline Prompt Edit Optional]
    H --> B
```

## Why This Vision for OSS Contributors

It gives contributors a clear contribution filter:

- improve evaluation rigor
- improve optimization quality
- improve explainability
- reduce friction in the quality loop

Features that do not support these goals should be explicitly justified before implementation.
