from prompt_engineering_system.infrastructure.adapters.judge.base import JudgeResult
from prompt_engineering_system.infrastructure.adapters.llm.langchain_common import (
    extract_json_object,
    parse_message_text,
)


def build_judge_prompt(*, rubric: str, input_payload: dict[str, object]) -> str:
    return (
        "You are a strict evaluator for prompt outputs.\n"
        f"Rubric: {rubric}\n"
        "Score output quality from 0.0 to 1.0.\n"
        "Return only valid JSON with keys: score, confidence, reason, failure_tags.\n"
        f"Input payload: {input_payload}"
    )


def parse_judge_response(*, raw_content: object, rubric: str) -> JudgeResult:
    raw_text = parse_message_text(raw_content)
    parsed = extract_json_object(raw_text)
    if parsed is None:
        return JudgeResult(
            score=0.5,
            confidence=0.3,
            reason=f"[{rubric}] Failed to parse judge JSON response.",
            failure_tags=["judge_invalid_response"],
            raw_response={"raw_text": raw_text},
        )

    score = parsed.get("score", 0.5)
    confidence = parsed.get("confidence", 0.5)
    reason = parsed.get("reason", "")
    failure_tags = parsed.get("failure_tags", [])

    safe_score = float(score) if isinstance(score, (int, float)) else 0.5
    safe_confidence = float(confidence) if isinstance(confidence, (int, float)) else None
    safe_reason = str(reason).strip() if reason else "No reason provided."
    safe_tags = [str(tag) for tag in failure_tags] if isinstance(failure_tags, list) else []
    safe_score = max(0.0, min(1.0, safe_score))

    return JudgeResult(
        score=safe_score,
        confidence=safe_confidence,
        reason=f"[{rubric}] {safe_reason}",
        failure_tags=safe_tags,
        raw_response=parsed,
    )
