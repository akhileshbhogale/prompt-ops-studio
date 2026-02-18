# Roadmap

## Purpose

This roadmap provides implementation direction and helps contributors pick impactful work items.

## Current Status

- Foundation in place:
  - FastAPI skeleton and DI
  - Postgres + Flyway baseline
  - Use-case intake APIs
  - Helm starter chart

## Milestones

## M1: Prompt Lifecycle Core

- Add `prompt_specs` and `prompt_versions` service/repository layer
- Implement `generate_prompt_graph` in `workflows/`
- Persist draft and promoted prompt versions
- Add structured output schema contracts

## M2: Evaluation Pipeline

- Benchmark dataset ingestion
- Deterministic metric runners
- LLM-as-judge integration with trace capture
- Eval summary endpoints and reports

## M3: Optimization Loop

- Candidate mutation strategies
- Ranking and guardrail logic
- A/B or bandit experiment assignment
- Automated promotion proposals

## M4: Human-in-the-Loop

- Feedback endpoints and labeling taxonomy
- Reviewer workflows and approval states
- Failure-mode tagging and root-cause classes

## M5: OSS and Production Readiness

- API versioning strategy
- Security docs and threat model
- CI pipelines for lint/test/migrations
- Helm hardening and environment profiles

## Good First Issues

- Add repository tests with DB fixtures
- Add request IDs and structured logging middleware
- Add `GET /use-cases/{id}` integration tests with real DB
- Add documentation for local Langfuse setup

## Working Agreement

- Prioritize small PRs with tests
- Keep migration scripts additive and reversible when possible
- Avoid breaking API contracts without discussion in issues
