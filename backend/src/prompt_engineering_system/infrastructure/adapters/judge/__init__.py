"""Judge adapters and registry."""

from prompt_engineering_system.infrastructure.adapters.judge.base import (
    JudgeAdapter,
    JudgeAdapterRegistry,
    JudgeResult,
)
from prompt_engineering_system.infrastructure.adapters.judge.bedrock_adapter import BedrockJudgeAdapter
from prompt_engineering_system.infrastructure.adapters.judge.gemini_adapter import GeminiJudgeAdapter
from prompt_engineering_system.infrastructure.adapters.judge.local_gguf_adapter import (
    LocalGGUFJudgeAdapter,
)
from prompt_engineering_system.infrastructure.adapters.judge.mock_adapter import MockJudgeAdapter
from prompt_engineering_system.infrastructure.adapters.judge.ollama_adapter import OllamaJudgeAdapter
from prompt_engineering_system.infrastructure.adapters.judge.openai_adapter import OpenAIJudgeAdapter

__all__ = [
    "BedrockJudgeAdapter",
    "GeminiJudgeAdapter",
    "JudgeAdapter",
    "JudgeAdapterRegistry",
    "JudgeResult",
    "LocalGGUFJudgeAdapter",
    "MockJudgeAdapter",
    "OllamaJudgeAdapter",
    "OpenAIJudgeAdapter",
]
