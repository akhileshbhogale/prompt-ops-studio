from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from prompt_engineering_system.infrastructure.db.session import get_db_session

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/livez")
def livez() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/readyz")
def readyz(db: Session = Depends(get_db_session)) -> dict[str, str]:
    db.execute(text("SELECT 1"))
    return {"status": "ready"}

