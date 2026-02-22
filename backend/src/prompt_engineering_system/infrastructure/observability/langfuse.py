from dataclasses import dataclass

from prompt_engineering_system.core.config import Settings


@dataclass(frozen=True, slots=True)
class LangfuseConfig:
    host: str | None
    public_key: str | None
    secret_key: str | None


def is_langfuse_enabled(settings: Settings) -> bool:
    """Return true when Langfuse credentials are available."""
    return bool(
        settings.langfuse_host
        and settings.langfuse_public_key
        and settings.langfuse_secret_key
    )
