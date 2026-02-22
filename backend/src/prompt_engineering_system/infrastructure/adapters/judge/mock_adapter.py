from prompt_engineering_system.infrastructure.adapters.judge.base import (
    JudgeAdapter,
    JudgeResult,
)


class MockJudgeAdapter(JudgeAdapter):
    def evaluate(
        self,
        *,
        model_name: str,
        rubric: str,
        input_payload: dict[str, object],
        timeout_ms: int,
    ) -> JudgeResult:
        del model_name
        del timeout_ms
        output_text = str(input_payload.get("output_text", "")).lower()
        expected = str(input_payload.get("expected_output", "")).lower()

        if expected and expected in output_text:
            score = 1.0
            failures: list[str] = []
            reason = "Expected output signal found in model response."
        elif expected:
            score = 0.0
            failures = ["judge_missing_expected"]
            reason = "Expected output signal missing from model response."
        else:
            # fallback heuristic when expected output is unavailable
            score = 0.7 if len(output_text.strip()) >= 20 else 0.3
            failures = [] if score >= 0.7 else ["judge_low_content"]
            reason = "Scored based on response completeness heuristic."

        return JudgeResult(
            score=score,
            confidence=0.8,
            reason=f"[{rubric}] {reason}",
            failure_tags=failures,
            raw_response={"rubric": rubric, "heuristic": "mock"},
        )
