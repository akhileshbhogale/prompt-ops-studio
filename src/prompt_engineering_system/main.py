from fastapi import FastAPI

from prompt_engineering_system.interfaces.api.routes.eval_suites import (
    router as eval_suites_router,
)
from prompt_engineering_system.interfaces.api.routes.evaluations import (
    router as evaluations_router,
)
from prompt_engineering_system.interfaces.api.routes.health import router as health_router
from prompt_engineering_system.interfaces.api.routes.output_schemas import (
    router as output_schemas_router,
)
from prompt_engineering_system.interfaces.api.routes.prompt_specs import (
    router as prompt_specs_router,
)
from prompt_engineering_system.interfaces.api.routes.prompt_runs import (
    router as prompt_runs_router,
)
from prompt_engineering_system.interfaces.api.routes.prompt_versions import (
    router as prompt_versions_router,
)
from prompt_engineering_system.interfaces.api.routes.use_cases import router as use_cases_router
from prompt_engineering_system.interfaces.api.routes.workflows import router as workflows_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="Prompt Engineering System",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )
    app.include_router(health_router)
    app.include_router(eval_suites_router)
    app.include_router(evaluations_router)
    app.include_router(output_schemas_router)
    app.include_router(prompt_specs_router)
    app.include_router(prompt_runs_router)
    app.include_router(prompt_versions_router)
    app.include_router(use_cases_router)
    app.include_router(workflows_router)
    return app


app = create_app()
