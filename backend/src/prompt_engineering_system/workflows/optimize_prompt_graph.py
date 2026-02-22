import time
from typing import TypedDict
from uuid import UUID

from langgraph.graph import END, StateGraph

from prompt_engineering_system.application.errors import (
    EntityNotFoundError,
    ExternalServiceError,
    ValidationError,
)
from prompt_engineering_system.application.services.evaluation_service import EvaluationService
from prompt_engineering_system.application.services.prompt_spec_service import PromptSpecService
from prompt_engineering_system.application.services.prompt_version_service import (
    PromptVersionService,
)
from prompt_engineering_system.core.config import Settings
from prompt_engineering_system.infrastructure.adapters.llm import LLMAdapterRegistry
from prompt_engineering_system.infrastructure.adapters.llm.langchain_common import extract_json_object


class OptimizePromptState(TypedDict, total=False):
    prompt_spec_id: UUID
    eval_suite_id: UUID
    base_prompt_version_id: UUID | None
    model_provider: str | None
    model_name: str | None
    params_json: dict[str, object]
    candidate_count: int
    min_overall_score: float
    base_prompt_version_id_resolved: UUID
    candidate_prompt_version_ids: list[UUID]
    candidate_scores: dict[str, float]
    best_prompt_version_id: UUID
    best_score: float
    promoted_prompt_version_id: UUID | None
    promoted: bool


class OptimizePromptGraph:
    def __init__(
        self,
        *,
        prompt_spec_service: PromptSpecService,
        prompt_version_service: PromptVersionService,
        evaluation_service: EvaluationService,
        adapter_registry: LLMAdapterRegistry,
        settings: Settings,
    ) -> None:
        self._prompt_spec_service = prompt_spec_service
        self._prompt_version_service = prompt_version_service
        self._evaluation_service = evaluation_service
        self._adapter_registry = adapter_registry
        self._settings = settings
        self._graph = self._build_graph()

    def run(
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
    ) -> OptimizePromptState:
        initial: OptimizePromptState = {
            "prompt_spec_id": prompt_spec_id,
            "eval_suite_id": eval_suite_id,
            "base_prompt_version_id": base_prompt_version_id,
            "candidate_count": candidate_count,
            "min_overall_score": min_overall_score,
            "model_provider": model_provider,
            "model_name": model_name,
            "params_json": params_json or {},
        }
        return self._graph.invoke(initial)

    def _build_graph(self):  # type: ignore[no-untyped-def]
        builder = StateGraph(OptimizePromptState)
        builder.add_node("resolve_base", self._resolve_base)
        builder.add_node("generate_candidates", self._generate_candidates)
        builder.add_node("evaluate_candidates", self._evaluate_candidates)
        builder.add_node("promote", self._promote_best)
        builder.set_entry_point("resolve_base")
        builder.add_edge("resolve_base", "generate_candidates")
        builder.add_edge("generate_candidates", "evaluate_candidates")
        builder.add_edge("evaluate_candidates", "promote")
        builder.add_edge("promote", END)
        return builder.compile()

    def _resolve_base(self, state: OptimizePromptState) -> OptimizePromptState:
        prompt_spec = self._prompt_spec_service.get_prompt_spec(state["prompt_spec_id"])
        if prompt_spec is None:
            raise EntityNotFoundError("Prompt spec not found")

        requested = state.get("base_prompt_version_id")
        if requested is not None:
            version = self._prompt_version_service.get_prompt_version(requested)
            if version is None:
                raise EntityNotFoundError("Base prompt version not found")
            if version.prompt_spec_id != prompt_spec.id:
                raise ValidationError("Base prompt version does not belong to prompt spec")
            state["base_prompt_version_id_resolved"] = version.id
            return state

        latest = self._prompt_version_service.get_latest_prompt_version(prompt_spec.id)
        if latest is None:
            raise EntityNotFoundError("No prompt version found for prompt spec")
        state["base_prompt_version_id_resolved"] = latest.id
        return state

    def _generate_candidates(self, state: OptimizePromptState) -> OptimizePromptState:
        base = self._prompt_version_service.get_prompt_version(
            state["base_prompt_version_id_resolved"],
        )
        if base is None:
            raise EntityNotFoundError("Base prompt version not found")
        candidate_count = max(1, min(5, state.get("candidate_count", 2)))
        candidate_ids: list[UUID] = []
        provider = state.get("model_provider") or self._settings.default_model_provider
        model_name = state.get("model_name") or self._settings.default_model_name
        adapter = self._adapter_registry.get(provider)
        if adapter is None:
            supported = ", ".join(self._adapter_registry.providers())
            raise ExternalServiceError(
                f"Unsupported model provider for optimization: {provider}. Supported providers: {supported}"
            )

        suffixes = [
            "Keep the response concise and actionable.",
            "Prefer bullet points when it improves clarity.",
            "Include brief reasoning steps before final answer.",
            "Use clear headings for structured readability.",
            "Optimize for factual precision and brevity.",
        ]
        for i in range(candidate_count):
            suffix = suffixes[i % len(suffixes)]
            mutation_prompt = (
                "You optimize prompt templates for quality.\n"
                "Return only valid JSON with keys: text_template, mutation_note.\n"
                f"Base template:\n{base.text_template}\n"
                f"Mutation goal: {suffix}\n"
                "Keep all original variables compatible."
            )
            template = f"{base.text_template}\n{suffix}"
            mutation_metadata: dict[str, object] = {
                "source": "optimize_prompt_graph",
                "strategy": suffix,
            }
            try:
                llm_result = adapter.invoke(
                    model_name=model_name,
                    prompt=mutation_prompt,
                    params=state.get("params_json", {}),
                    timeout_ms=self._settings.model_timeout_ms,
                )
                parsed = extract_json_object(llm_result.output_text)
                if parsed is not None and isinstance(parsed.get("text_template"), str):
                    template = str(parsed["text_template"])
                    mutation_metadata["mutation_note"] = str(parsed.get("mutation_note", ""))
                    mutation_metadata["provider"] = provider
                    mutation_metadata["model_name"] = model_name
            except Exception:
                # Keep deterministic fallback mutation if provider call fails.
                pass
            semantic_version = f"{base.semantic_version}-opt-{int(time.time())}-{i + 1}"
            candidate = self._prompt_version_service.create_prompt_version(
                prompt_spec_id=base.prompt_spec_id,
                semantic_version=semantic_version,
                text_template=template,
                variables=base.variables,
                parent_version_id=base.id,
                mutation_metadata=mutation_metadata,
                status="candidate",
            )
            candidate_ids.append(candidate.id)

        state["candidate_prompt_version_ids"] = candidate_ids
        return state

    def _evaluate_candidates(self, state: OptimizePromptState) -> OptimizePromptState:
        scores: dict[str, float] = {}
        best_id: UUID | None = None
        best_score = -1.0
        for candidate_id in state["candidate_prompt_version_ids"]:
            evaluation = self._evaluation_service.run_evaluation(
                eval_suite_id=state["eval_suite_id"],
                prompt_version_id=candidate_id,
                model_provider=state.get("model_provider"),
                model_name=state.get("model_name"),
                params_json=state.get("params_json", {}),
            )
            score = float(evaluation.summary_json.get("overall_score", 0.0))
            scores[str(candidate_id)] = score
            if score > best_score:
                best_score = score
                best_id = candidate_id

        if best_id is None:
            raise ValidationError("No candidates evaluated")

        state["candidate_scores"] = scores
        state["best_prompt_version_id"] = best_id
        state["best_score"] = best_score
        return state

    def _promote_best(self, state: OptimizePromptState) -> OptimizePromptState:
        threshold = state.get("min_overall_score", 0.0)
        best_score = state["best_score"]
        best_id = state["best_prompt_version_id"]
        if best_score >= threshold:
            promoted = self._prompt_version_service.update_prompt_version_status(
                prompt_version_id=best_id,
                status="promoted",
            )
            state["promoted"] = True
            state["promoted_prompt_version_id"] = promoted.id
        else:
            state["promoted"] = False
            state["promoted_prompt_version_id"] = None
        return state
