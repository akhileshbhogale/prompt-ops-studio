from fastapi import FastAPI

from prompt_engineering_system.interfaces.api.routes.health import router as health_router
from prompt_engineering_system.interfaces.api.routes.use_cases import router as use_cases_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="Prompt Engineering System",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )
    app.include_router(health_router)
    app.include_router(use_cases_router)
    return app


app = create_app()
