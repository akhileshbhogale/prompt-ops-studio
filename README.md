# Prompt Engineering System

Model-agnostic Prompt Engineering System for generating, evaluating, and optimizing prompts with observability and versioned workflows.

Stack:

- Python + FastAPI
- LangChain + LangGraph
- Langfuse
- PostgreSQL + Flyway
- Docker Compose + Dev Containers
- Helm

## Why This Project

This repository provides an opinionated, open architecture for:

- prompt generation from use-case intents
- iterative prompt optimization and evaluation
- experiment tracking and prompt version lineage
- human-in-the-loop refinement workflows

## Repository Layout

```text
backend/src/prompt_engineering_system/  # Backend application source
backend/src/prompt_engineering_system/application/services/        # Canonical app services
backend/src/prompt_engineering_system/infrastructure/adapters/     # LLM/judge adapters
backend/src/prompt_engineering_system/infrastructure/observability/ # Langfuse integration hooks
backend/tests/                          # Backend automated tests
frontend/                               # React frontend (Vite)
flyway/                          # SQL migrations
helm/prompt-engineering-system/  # Helm chart
docs/                            # Architecture and roadmap docs
```

## Quickstart (Local)

1. Copy env values:

```bash
cp .env.example .env
```

2. Start services:

```bash
docker compose up --build
```

3. Verify backend and frontend:

```bash
curl http://localhost:8000/health/livez
curl http://localhost:8000/health/readyz
open http://localhost:8080
```

Langfuse (self-hosted via Docker Compose):

- Dashboard URL: `http://localhost:3000`
- Backend default internal host: `http://langfuse:3000`

## API (Prototype, Unversioned)

Current implementation exposes the following legacy/prototype endpoints:

- `POST /use-cases`
- `GET /use-cases`
- `GET /use-cases/{use_case_id}`
- `GET /use-cases/{use_case_id}/workspace`
- `POST /output-schemas`
- `GET /output-schemas`
- `GET /output-schemas/{output_schema_id}`
- `POST /prompt-specs`
- `GET /prompt-specs?use_case_id=<uuid>`
- `GET /prompt-specs/{prompt_spec_id}`
- `POST /prompt-versions`
- `GET /prompt-versions?prompt_spec_id=<uuid>`
- `GET /prompt-versions/{prompt_version_id}`
- `PATCH /prompt-versions/{prompt_version_id}/status`
- `POST /prompt-versions/{prompt_version_id}/render`
- `POST /prompt-versions/{prompt_version_id}/validate-output`
- `POST /prompt-runs/execute`
- `GET /prompt-runs?prompt_version_id=<uuid>`
- `GET /prompt-runs/{model_run_id}`
- `POST /eval-suites`
- `GET /eval-suites?use_case_id=<uuid>`
- `GET /eval-suites/{eval_suite_id}`
- `POST /evaluations/run`
- `GET /evaluations/{evaluation_run_id}`
- `GET /evaluations/{evaluation_run_id}/results`
- `POST /feedback-events`
- `GET /feedback-events`
- `GET /feedback-events/{feedback_event_id}`
- `GET /hitl/review-queue`
- `POST /hitl/optimize-from-feedback`
- `POST /workflows/generate-prompt`
- `POST /workflows/optimize-prompt`

Target API contracts for the evaluation-first MVP are documented in:

- `docs/API_CONTRACTS_QUALITY_LOOP.md`
- `docs/API_MIGRATION_PLAN.md`

The target model keeps one responsibility per API while reducing UI orchestration complexity by introducing quality-loop contracts (`/quality/*`) and an optional BFF layer for seamless SPA UX.

Sample create request:

```bash
curl -X POST http://localhost:8000/use-cases \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Research Summarization",
    "domain": "research",
    "objective": "Summarize technical papers with citations",
    "constraints_json": {"max_tokens": 600},
    "risk_tier": "medium",
    "owner_team": "ai-platform"
  }'
```

Prompt template placeholders use `{{variable_name}}` syntax.

Supported model providers in this MVP build:

- `mock` (default)
- `local_gguf` (OpenAI-compatible local server for GGUF files)
- `ollama`
- `openai`
- `gemini`
- `bedrock`

Provider credentials/endpoints are read from environment variables (see `.env.example`).

For self-hosted Langfuse tracing:

1. Open `http://localhost:3000` and create/login to your local Langfuse instance.
2. Create a Langfuse project and copy its `public` and `secret` API keys.
3. Put those keys in `.env` as `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY`.
4. Restart backend: `docker compose up -d --build backend`.

### Local GGUF Model (llama.cpp) Quickstart

Run an OpenAI-compatible local server from your GGUF file, for example:

```bash
./llama-server -m /models/Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf --port 8081
```

Then set:

```bash
LOCAL_LLM_BASE_URL=http://localhost:8081/v1
LOCAL_LLM_API_KEY=local
DEFAULT_MODEL_PROVIDER=local_gguf
DEFAULT_MODEL_NAME=Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf
```

You can also choose provider `local_gguf` in the React UI Model Runtime panel.

Evaluation supports deterministic metrics and LLM-as-judge metrics. Example judge metric definition:

```json
{"name":"judge_quality_v1","type":"llm_judge","rubric":"quality_v1"}
```

## Helm (Dev)

```bash
helm dependency update helm/prompt-engineering-system
helm install pes-dev helm/prompt-engineering-system
```

Use external Postgres:

```bash
helm install pes-dev helm/prompt-engineering-system \
  --set postgresql.enabled=false \
  --set env.DB_HOST=my-postgres-host
```

## API Smoke Test (Newman)

Install Newman:

```bash
npm install -g newman
```

Run collection against local app:

```bash
make newman-test
```

Windows PowerShell options:

```powershell
./scripts/newman-test.ps1
./scripts/newman-test.ps1 -BaseUrl http://localhost:8000
./scripts/newman-test.ps1 -HtmlReport
```

## Interactive Wireframes (API-Backed Demo)

1. Start API services:

```bash
docker compose up --build
```

2. Start static server for wireframes:

```bash
python -m http.server 8081
```

3. Open `http://localhost:8081/docs/wireframes/index.html` and walk through pages 1 -> 4.

## Frontend Dev (React)

Run frontend locally in dev mode:

```bash
cd frontend
npm install
npm run dev
```

Frontend dev URL: `http://localhost:5173`
Backend API URL: `http://localhost:8000`

## Documentation

- MVP workflows (start here): `docs/MVP_WORKFLOWS.md`
- Product vision: `docs/PRODUCT_VISION.md`
- UI/UX contributor guide: `docs/UI_UX_CONTRIBUTING.md`
- Quality-loop API contracts: `docs/API_CONTRACTS_QUALITY_LOOP.md`
- API migration plan: `docs/API_MIGRATION_PLAN.md`
- Architecture: `docs/ARCHITECTURE.md`
- Roadmap: `docs/ROADMAP.md`
- Docs index: `docs/README.md`
- Contributing guide: `CONTRIBUTING.md`
- Code of conduct: `CODE_OF_CONDUCT.md`
- Security policy: `SECURITY.md`

## Contributing

Contributions are welcome. Start with `CONTRIBUTING.md` for setup, branch strategy, quality checks, and PR expectations.

## Development Environment Note

Dependencies should be installed inside the containerized environment; avoid mounting a host `.venv` into dev containers.
