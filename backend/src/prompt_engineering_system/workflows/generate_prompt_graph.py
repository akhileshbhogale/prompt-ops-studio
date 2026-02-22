from typing import TypedDict
from uuid import UUID
import re

from langgraph.graph import END, StateGraph

from prompt_engineering_system.application.errors import EntityNotFoundError, ExternalServiceError
from prompt_engineering_system.application.services.prompt_spec_service import PromptSpecService
from prompt_engineering_system.application.services.prompt_version_service import (
    PromptVersionService,
)
from prompt_engineering_system.core.config import Settings
from prompt_engineering_system.domain.repositories import UseCaseRepository
from prompt_engineering_system.infrastructure.adapters.llm import LLMAdapterRegistry
from prompt_engineering_system.infrastructure.adapters.llm.langchain_common import extract_json_object


class GeneratePromptState(TypedDict, total=False):
    use_case_id: UUID
    schema_id: str | None
    output_schema_id: UUID | None
    use_case_name: str
    use_case_objective: str
    prompt_spec_id: UUID
    prompt_version_id: UUID
    generated_template: str
    generated_variables: list[str]
    error: str


_PLACEHOLDER_PATTERN = re.compile(r"\{\{([a-zA-Z_][a-zA-Z0-9_]*)\}\}")


class GeneratePromptGraph:
    def __init__(
        self,
        *,
        use_case_repository: UseCaseRepository,
        prompt_spec_service: PromptSpecService,
        prompt_version_service: PromptVersionService,
        adapter_registry: LLMAdapterRegistry,
        settings: Settings,
    ) -> None:
        self._use_case_repository = use_case_repository
        self._prompt_spec_service = prompt_spec_service
        self._prompt_version_service = prompt_version_service
        self._adapter_registry = adapter_registry
        self._settings = settings
        self._graph = self._build_graph()

    def run(
        self,
        *,
        use_case_id: UUID,
        schema_id: str | None,
        output_schema_id: UUID | None,
    ) -> GeneratePromptState:
        initial: GeneratePromptState = {
            "use_case_id": use_case_id,
            "schema_id": schema_id,
            "output_schema_id": output_schema_id,
        }
        return self._graph.invoke(initial)

    def _build_graph(self):  # type: ignore[no-untyped-def]
        builder = StateGraph(GeneratePromptState)
        builder.add_node("load_use_case", self._load_use_case)
        builder.add_node("build_prompt", self._build_prompt)
        builder.add_node("persist", self._persist_prompt)
        builder.set_entry_point("load_use_case")
        builder.add_edge("load_use_case", "build_prompt")
        builder.add_edge("build_prompt", "persist")
        builder.add_edge("persist", END)
        return builder.compile()

    def _load_use_case(self, state: GeneratePromptState) -> GeneratePromptState:
        use_case_id = state["use_case_id"]
        use_case = self._use_case_repository.get_by_id(use_case_id)
        if use_case is None:
            raise EntityNotFoundError("Use case not found")
        state["use_case_name"] = use_case.name
        state["use_case_objective"] = use_case.objective
        return state

    def _build_prompt(self, state: GeneratePromptState) -> GeneratePromptState:
        objective = state.get("use_case_objective", "Assist the user.")
        provider = self._settings.default_model_provider
        model_name = self._settings.default_model_name
        adapter = self._adapter_registry.get(provider)
        if adapter is None:
            supported = ", ".join(self._adapter_registry.providers())
            raise ExternalServiceError(
                f"Unsupported model provider for generation: {provider}. Supported providers: {supported}"
            )

        llm_prompt = (
            "You design production-grade LLM prompt templates.\n"
            "Return only valid JSON with keys: text_template (string), variables (array of strings).\n"
            "The template must use {{variable_name}} placeholders and be concise.\n"
            f"Use case objective: {objective}\n"
            f"Use case name: {state.get('use_case_name', '')}\n"
            "Output schema id: "
            f"{state.get('output_schema_id') or 'none'}"
        )
        try:
            llm_result = adapter.invoke(
                model_name=model_name,
                prompt=llm_prompt,
                params={"temperature": 0.2},
                timeout_ms=self._settings.model_timeout_ms,
            )
            parsed = extract_json_object(llm_result.output_text)
            if parsed is not None:
                template = parsed.get("text_template")
                variables = parsed.get("variables")
                if isinstance(template, str) and isinstance(variables, list):
                    valid_variables = [
                        str(variable).strip()
                        for variable in variables
                        if str(variable).strip()
                    ]
                    extracted_variables = sorted(set(_PLACEHOLDER_PATTERN.findall(template)))
                    if valid_variables and sorted(set(valid_variables)) == extracted_variables:
                        state["generated_template"] = template
                        state["generated_variables"] = extracted_variables
                        return state
        except Exception:
            # Fallback template ensures the graph still progresses in dev environments.
            pass

        template = (
            "You are a high-precision assistant.\n"
            f"Objective: {objective}\n"
            "User Request: {{user_input}}\n"
            "Return a clear and concise response."
        )
        state["generated_template"] = template
        state["generated_variables"] = ["user_input"]
        return state

    def _persist_prompt(self, state: GeneratePromptState) -> GeneratePromptState:
        prompt_spec = self._prompt_spec_service.create_prompt_spec(
            use_case_id=state["use_case_id"],
            schema_id=state.get("schema_id"),
            output_schema_id=state.get("output_schema_id"),
            instruction_blocks=[
                {
                    "role": "system",
                    "content": "Follow instructions exactly and keep responses grounded.",
                }
            ],
            tool_policy={"allow_tools": False},
            rag_policy={"enabled": False},
        )
        version = self._prompt_version_service.create_prompt_version(
            prompt_spec_id=prompt_spec.id,
            semantic_version="1.0.0",
            text_template=state["generated_template"],
            variables=state["generated_variables"],
            parent_version_id=None,
            mutation_metadata={"source": "generate_prompt_graph"},
            status="draft",
        )
        state["prompt_spec_id"] = prompt_spec.id
        state["prompt_version_id"] = version.id
        return state
