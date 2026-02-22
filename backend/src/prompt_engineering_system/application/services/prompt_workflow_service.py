from uuid import UUID

from prompt_engineering_system.workflows import GeneratePromptGraph, OptimizePromptGraph
from prompt_engineering_system.infrastructure.observability import ObservabilityTracer


class PromptWorkflowService:
    def __init__(
        self,
        *,
        generate_prompt_graph: GeneratePromptGraph,
        optimize_prompt_graph: OptimizePromptGraph,
        tracer: ObservabilityTracer | None = None,
    ) -> None:
        self._generate_prompt_graph = generate_prompt_graph
        self._optimize_prompt_graph = optimize_prompt_graph
        self._tracer = tracer

    def generate_prompt(
        self,
        *,
        use_case_id: UUID,
        schema_id: str | None,
        output_schema_id: UUID | None,
    ) -> dict[str, object]:
        try:
            state = self._generate_prompt_graph.run(
                use_case_id=use_case_id,
                schema_id=schema_id,
                output_schema_id=output_schema_id,
            )
        except Exception as exc:
            self._record_trace(
                name="workflow.generate_prompt",
                input_payload={
                    "use_case_id": str(use_case_id),
                    "schema_id": schema_id,
                    "output_schema_id": str(output_schema_id) if output_schema_id else None,
                },
                output_payload=None,
                metadata={"status": "error"},
                level="ERROR",
                status_message=str(exc),
            )
            raise
        result = {
            "use_case_id": use_case_id,
            "prompt_spec_id": state["prompt_spec_id"],
            "prompt_version_id": state["prompt_version_id"],
            "generated_template": state["generated_template"],
            "generated_variables": state["generated_variables"],
        }
        self._record_trace(
            name="workflow.generate_prompt",
            input_payload={"use_case_id": str(use_case_id)},
            output_payload={
                "prompt_spec_id": str(result["prompt_spec_id"]),
                "prompt_version_id": str(result["prompt_version_id"]),
            },
            metadata={"status": "completed"},
        )
        return result

    def optimize_prompt(
        self,
        *,
        prompt_spec_id: UUID,
        eval_suite_id: UUID,
        base_prompt_version_id: UUID | None,
        candidate_count: int,
        min_overall_score: float,
        model_provider: str | None,
        model_name: str | None,
        params_json: dict[str, object] | None,
    ) -> dict[str, object]:
        try:
            state = self._optimize_prompt_graph.run(
                prompt_spec_id=prompt_spec_id,
                eval_suite_id=eval_suite_id,
                base_prompt_version_id=base_prompt_version_id,
                candidate_count=candidate_count,
                min_overall_score=min_overall_score,
                model_provider=model_provider,
                model_name=model_name,
                params_json=params_json or {},
            )
        except Exception as exc:
            self._record_trace(
                name="workflow.optimize_prompt",
                input_payload={
                    "prompt_spec_id": str(prompt_spec_id),
                    "eval_suite_id": str(eval_suite_id),
                    "candidate_count": candidate_count,
                },
                output_payload=None,
                metadata={"status": "error"},
                level="ERROR",
                status_message=str(exc),
            )
            raise
        result = {
            "prompt_spec_id": prompt_spec_id,
            "best_prompt_version_id": state["best_prompt_version_id"],
            "best_score": state["best_score"],
            "candidate_scores": state["candidate_scores"],
            "promoted": state["promoted"],
            "promoted_prompt_version_id": state.get("promoted_prompt_version_id"),
        }
        self._record_trace(
            name="workflow.optimize_prompt",
            input_payload={
                "prompt_spec_id": str(prompt_spec_id),
                "eval_suite_id": str(eval_suite_id),
            },
            output_payload={
                "best_prompt_version_id": str(result["best_prompt_version_id"]),
                "best_score": result["best_score"],
                "promoted": result["promoted"],
            },
            metadata={"status": "completed"},
        )
        return result

    def _record_trace(
        self,
        *,
        name: str,
        input_payload: dict[str, object],
        output_payload: dict[str, object] | None,
        metadata: dict[str, object],
        level: str = "DEFAULT",
        status_message: str | None = None,
    ) -> None:
        if self._tracer is None:
            return
        self._tracer.record(
            name=name,
            input_payload=input_payload,
            output_payload=output_payload,
            metadata=metadata,
            level=level,
            status_message=status_message,
        )
