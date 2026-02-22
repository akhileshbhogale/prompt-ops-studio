import json
import re
from collections.abc import Mapping
from typing import Any


def parse_message_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        chunks: list[str] = []
        for item in content:
            if isinstance(item, str):
                chunks.append(item)
                continue
            if isinstance(item, Mapping):
                text = item.get("text")
                if isinstance(text, str):
                    chunks.append(text)
        return "\n".join(chunks).strip()
    return str(content)


def parse_usage_metadata(response: Any) -> tuple[int | None, int | None]:
    usage_metadata = getattr(response, "usage_metadata", None)
    if isinstance(usage_metadata, Mapping):
        in_tokens = usage_metadata.get("input_tokens")
        out_tokens = usage_metadata.get("output_tokens")
        if isinstance(in_tokens, int) or in_tokens is None:
            if isinstance(out_tokens, int) or out_tokens is None:
                return in_tokens, out_tokens

    response_metadata = getattr(response, "response_metadata", None)
    if isinstance(response_metadata, Mapping):
        token_usage = response_metadata.get("token_usage")
        if isinstance(token_usage, Mapping):
            in_tokens = token_usage.get("prompt_tokens")
            out_tokens = token_usage.get("completion_tokens")
            if isinstance(in_tokens, int) or in_tokens is None:
                if isinstance(out_tokens, int) or out_tokens is None:
                    return in_tokens, out_tokens
    return None, None


def extract_json_object(raw_text: str) -> dict[str, object] | None:
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        loaded = json.loads(text)
    except json.JSONDecodeError:
        return None
    if isinstance(loaded, dict):
        return loaded
    return None
