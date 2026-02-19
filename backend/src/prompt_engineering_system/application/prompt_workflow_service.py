from uuid import UUID

from prompt_engineering_system.workflows import GeneratePromptGraph, OptimizePromptGraph


class PromptWorkflowService:
    def __init__(
        self,
        *,
        generate_prompt_graph: GeneratePromptGraph,
        optimize_prompt_graph: OptimizePromptGraph,
    ) -> None:
        self._generate_prompt_graph = generate_prompt_graph
        self._optimize_prompt_graph = optimize_prompt_graph

    def generate_prompt(
        self,
        *,
        use_case_id: UUID,
        schema_id: str | None,
        output_schema_id: UUID | None,
    ) -> dict[str, object]:
        state = self._generate_prompt_graph.run(
            use_case_id=use_case_id,
            schema_id=schema_id,
            output_schema_id=output_schema_id,
        )
        return {
            "use_case_id": use_case_id,
            "prompt_spec_id": state["prompt_spec_id"],
            "prompt_version_id": state["prompt_version_id"],
            "generated_template": state["generated_template"],
            "generated_variables": state["generated_variables"],
        }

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
        return {
            "prompt_spec_id": prompt_spec_id,
            "best_prompt_version_id": state["best_prompt_version_id"],
            "best_score": state["best_score"],
            "candidate_scores": state["candidate_scores"],
            "promoted": state["promoted"],
            "promoted_prompt_version_id": state.get("promoted_prompt_version_id"),
        }

