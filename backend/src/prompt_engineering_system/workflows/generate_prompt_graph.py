from typing import TypedDict
from uuid import UUID

from langgraph.graph import END, StateGraph

from prompt_engineering_system.application.errors import EntityNotFoundError
from prompt_engineering_system.application.services.prompt_spec_service import PromptSpecService
from prompt_engineering_system.application.services.prompt_version_service import (
    PromptVersionService,
)
from prompt_engineering_system.domain.repositories import UseCaseRepository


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


class GeneratePromptGraph:
    def __init__(
        self,
        *,
        use_case_repository: UseCaseRepository,
        prompt_spec_service: PromptSpecService,
        prompt_version_service: PromptVersionService,
    ) -> None:
        self._use_case_repository = use_case_repository
        self._prompt_spec_service = prompt_spec_service
        self._prompt_version_service = prompt_version_service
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

    @staticmethod
    def _build_prompt(state: GeneratePromptState) -> GeneratePromptState:
        objective = state.get("use_case_objective", "Assist the user.")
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
