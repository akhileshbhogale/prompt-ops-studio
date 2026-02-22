from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from prompt_engineering_system.core.config import Settings
from prompt_engineering_system.infrastructure.observability.langfuse import is_langfuse_enabled


@dataclass(slots=True)
class ObservabilityTracer:
    """Best-effort tracing wrapper. Never raises to caller."""

    _client: Any | None

    @classmethod
    def from_settings(cls, settings: Settings) -> "ObservabilityTracer":
        if not is_langfuse_enabled(settings):
            return cls(_client=None)
        try:
            from langfuse import Langfuse

            client = Langfuse(
                public_key=settings.langfuse_public_key,
                secret_key=settings.langfuse_secret_key,
                host=settings.langfuse_host,
            )
            return cls(_client=client)
        except Exception:
            return cls(_client=None)

    def record(
        self,
        *,
        name: str,
        input_payload: dict[str, object] | None = None,
        output_payload: dict[str, object] | None = None,
        metadata: dict[str, object] | None = None,
        level: str = "DEFAULT",
        status_message: str | None = None,
    ) -> None:
        if self._client is None:
            return
        try:
            kwargs: dict[str, object] = {
                "name": name,
                "input": input_payload or {},
                "metadata": metadata or {},
                "level": level,
            }
            if output_payload is not None:
                kwargs["output"] = output_payload
            if status_message is not None:
                kwargs["status_message"] = status_message

            trace_fn = getattr(self._client, "trace", None)
            if callable(trace_fn):
                trace_fn(**kwargs)
                return
            event_fn = getattr(self._client, "event", None)
            if callable(event_fn):
                event_fn(name=name, input=input_payload or {}, metadata=metadata or {})
        except Exception:
            # Observability must never affect application execution.
            return
