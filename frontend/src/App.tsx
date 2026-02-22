
import { useEffect, useMemo, useState } from "react";

import {
  API_BASE_URL,
  EvalSuite,
  EvaluationResult,
  PromptRun,
  PromptSpec,
  PromptVersion,
  ReviewQueueItem,
  WorkspaceSnapshot,
  createEvalSuite,
  createFeedbackEvent,
  createOutputSchema,
  createPromptSpec,
  createPromptVersion,
  createUseCase,
  executePromptRun,
  generatePrompt,
  getReviewQueue,
  getWorkspace,
  listEvalSuites,
  listEvaluationResults,
  listOutputSchemas,
  listFeedbackEvents,
  listPromptRuns,
  listPromptSpecs,
  listPromptVersions,
  listUseCases,
  optimizeFromFeedback,
  optimizePrompt,
  renderPrompt,
  runEvaluation,
  updatePromptVersionStatus,
  validateOutput,
} from "./api";

type Stage = "intake" | "workspace" | "prompt" | "evaluate" | "hitl";

const DEFAULT_USE_CASE = {
  name: "Data Engineering Tutor",
  domain: "tutoring",
  objective:
    "Answer interview questions with concise bullets, examples, and factual grounding.",
  constraints_json: { style: "concise", no_hallucinations: true },
  risk_tier: "medium",
  owner_team: "ml-platform",
};

const DEFAULT_SCHEMA = {
  name: "tutor_response",
  version: "1.0.0",
  schema_json: {
    type: "object",
    properties: {
      answer: { type: "string" },
      examples: { type: "array", items: { type: "string" } },
      confidence: { type: "number" },
    },
    required: ["answer", "examples", "confidence"],
  },
};

const DEFAULT_EVAL_CASES = `[
  {"id": "case-1", "inputs": {"question": "What is medallion architecture?"}, "expected_output": "bronze silver gold"},
  {"id": "case-2", "inputs": {"question": "When to use star schema?"}, "expected_output": "analytics fact table dimension"}
]`;

const DEFAULT_METRICS = `[
  {"name": "format_valid", "type": "deterministic"},
  {"name": "judge_quality_v1", "type": "llm_judge", "rubric": "quality_v1"}
]`;

export function App() {
  const [stage, setStage] = useState<Stage>("intake");
  const [status, setStatus] = useState<string>("Ready.");
  const [loading, setLoading] = useState<boolean>(false);

  const [useCases, setUseCases] = useState<Array<{ id: string; name: string }>>([]);
  const [selectedUseCaseId, setSelectedUseCaseId] = useState<string>("");
  const [workspace, setWorkspace] = useState<WorkspaceSnapshot | null>(null);

  const [outputSchemas, setOutputSchemas] = useState<Array<{ id: string; name: string; version: string }>>(
    [],
  );
  const [specSchemaId, setSpecSchemaId] = useState<string>("");

  const [promptSpecs, setPromptSpecs] = useState<PromptSpec[]>([]);
  const [selectedPromptSpecId, setSelectedPromptSpecId] = useState<string>("");
  const [promptVersions, setPromptVersions] = useState<PromptVersion[]>([]);
  const [selectedPromptVersionId, setSelectedPromptVersionId] = useState<string>("");
  const [promptRuns, setPromptRuns] = useState<PromptRun[]>([]);

  const [versionSemver, setVersionSemver] = useState<string>("0.0.1");
  const [versionTemplate, setVersionTemplate] = useState<string>(
    "You are an expert assistant.\nUser question: {{question}}\nReturn a concise answer.",
  );
  const [versionVariables, setVersionVariables] = useState<string>("question");
  const [runInputsText, setRunInputsText] = useState<string>(
    "{\"question\":\"What is medallion architecture?\"}",
  );
  const [renderedPrompt, setRenderedPrompt] = useState<string>("");
  const [validationPayload, setValidationPayload] = useState<string>(
    "{\"answer\":\"Medallion architecture is a layered data design.\",\"examples\":[\"bronze/silver/gold\"],\"confidence\":0.82}",
  );
  const [validationResult, setValidationResult] = useState<string>("");
  const [selectedModelProvider, setSelectedModelProvider] = useState<string>("mock");
  const [selectedModelName, setSelectedModelName] = useState<string>("mock-echo");
  const [modelParamsText, setModelParamsText] = useState<string>("{}");

  const [evalSuites, setEvalSuites] = useState<EvalSuite[]>([]);
  const [selectedEvalSuiteId, setSelectedEvalSuiteId] = useState<string>("");
  const [evalDatasetRef, setEvalDatasetRef] = useState<string>("inline://mvp-cases");
  const [evalSuiteName, setEvalSuiteName] = useState<string>("MVP quality suite");
  const [evalCasesText, setEvalCasesText] = useState<string>(DEFAULT_EVAL_CASES);
  const [evalMetricsText, setEvalMetricsText] = useState<string>(DEFAULT_METRICS);
  const [latestEvaluationRunId, setLatestEvaluationRunId] = useState<string>("");
  const [evaluationResults, setEvaluationResults] = useState<EvaluationResult[]>([]);
  const [optimizeResult, setOptimizeResult] = useState<string>("");

  const [reviewQueue, setReviewQueue] = useState<ReviewQueueItem[]>([]);
  const [reviewMinScore, setReviewMinScore] = useState<string>("0.75");
  const [selectedQueueRunId, setSelectedQueueRunId] = useState<string>("");
  const [feedbackDecision, setFeedbackDecision] = useState<string>("revise");
  const [feedbackRating, setFeedbackRating] = useState<string>("3");
  const [feedbackCorrection, setFeedbackCorrection] = useState<string>("");
  const [feedbackNotes, setFeedbackNotes] = useState<string>("");
  const [feedbackResult, setFeedbackResult] = useState<string>("");
  const [feedbackEvents, setFeedbackEvents] = useState<Array<{
    id: string;
    decision: string | null;
    rating: number | null;
    run_id: string | null;
    created_at: string;
  }>>([]);
  const [hitlOptimizeResult, setHitlOptimizeResult] = useState<string>("");

  useEffect(() => {
    void refreshUseCases();
    void refreshOutputSchemas();
  }, []);

  async function refreshUseCases() {
    try {
      const items = await listUseCases();
      setUseCases(items.map((item) => ({ id: item.id, name: item.name })));
      if (!selectedUseCaseId && items.length > 0) {
        setSelectedUseCaseId(items[0].id);
      }
    } catch (error) {
      setStatus(String(error));
    }
  }

  async function refreshOutputSchemas() {
    try {
      const items = await listOutputSchemas();
      const mapped = items.map((item) => ({
        id: item.id,
        name: item.name,
        version: item.version,
      }));
      setOutputSchemas(mapped);
      if (!specSchemaId && mapped.length > 0) {
        setSpecSchemaId(mapped[0].id);
      }
    } catch (error) {
      setStatus(String(error));
    }
  }

  function parseJsonObject(text: string): Record<string, unknown> {
    const parsed = JSON.parse(text);
    if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
      throw new Error("JSON payload must be an object.");
    }
    return parsed as Record<string, unknown>;
  }

  function parseJsonArray(text: string): Array<Record<string, unknown>> {
    const parsed = JSON.parse(text);
    if (!Array.isArray(parsed)) {
      throw new Error("JSON payload must be an array.");
    }
    return parsed as Array<Record<string, unknown>>;
  }

  function parseOptionalModelParams(text: string): Record<string, unknown> {
    const trimmed = text.trim();
    if (!trimmed) {
      return {};
    }
    return parseJsonObject(trimmed);
  }

  function normalizeEvalCases(
    rawCases: Array<Record<string, unknown>>,
  ): Array<Record<string, unknown>> {
    return rawCases.map((item) => {
      const normalized: Record<string, unknown> = { ...item };
      if (!("inputs" in normalized) && "input" in normalized) {
        normalized.inputs = normalized.input;
      }
      if (!("expected_output" in normalized) && "expected" in normalized) {
        const expected = normalized.expected;
        if (typeof expected === "string") {
          normalized.expected_output = expected;
        } else {
          normalized.expected_output = JSON.stringify(expected);
        }
      }
      return normalized;
    });
  }

  async function loadWorkspace(useCaseId: string) {
    if (!useCaseId) {
      setStatus("Select a use case first.");
      return;
    }
    const snapshot = await getWorkspace(useCaseId);
    setWorkspace(snapshot);
  }

  async function loadPromptSpecs(useCaseId: string) {
    const specs = await listPromptSpecs(useCaseId);
    setPromptSpecs(specs);
    const nextSpecId = specs[0]?.id ?? "";
    setSelectedPromptSpecId(nextSpecId);
    if (nextSpecId) {
      await loadPromptVersions(nextSpecId);
    } else {
      setPromptVersions([]);
      setSelectedPromptVersionId("");
      setPromptRuns([]);
    }
  }

  async function loadPromptVersions(promptSpecId: string) {
    const versions = await listPromptVersions(promptSpecId);
    setPromptVersions(versions);
    const nextVersionId = versions[0]?.id ?? "";
    setSelectedPromptVersionId(nextVersionId);
    if (nextVersionId) {
      await loadPromptRuns(nextVersionId);
    } else {
      setPromptRuns([]);
    }
  }

  async function loadPromptRuns(promptVersionId: string) {
    const runs = await listPromptRuns(promptVersionId);
    setPromptRuns(runs);
  }

  async function loadEvalSuites(useCaseId: string) {
    const suites = await listEvalSuites(useCaseId);
    setEvalSuites(suites);
    if (suites.length > 0) {
      setSelectedEvalSuiteId(suites[0].id);
    }
  }

  async function runIntakeBootstrap() {
    setLoading(true);
    setStatus("Creating use case, schema, and generated prompt...");
    try {
      const useCase = await createUseCase(DEFAULT_USE_CASE);
      const schema = await createOutputSchema(DEFAULT_SCHEMA);
      await generatePrompt({ use_case_id: useCase.id, output_schema_id: schema.id });
      setSelectedUseCaseId(useCase.id);
      await Promise.all([refreshUseCases(), refreshOutputSchemas()]);
      await loadWorkspace(useCase.id);
      setStage("workspace");
      setStatus("Intake bootstrap complete.");
    } catch (error) {
      setStatus(String(error));
    } finally {
      setLoading(false);
    }
  }

  async function hydratePromptStudio() {
    if (!selectedUseCaseId) {
      setStatus("Select a use case first.");
      return;
    }
    setLoading(true);
    setStatus("Loading prompt studio...");
    try {
      await Promise.all([loadWorkspace(selectedUseCaseId), loadPromptSpecs(selectedUseCaseId)]);
      setStage("prompt");
      setStatus("Prompt studio loaded.");
    } catch (error) {
      setStatus(String(error));
    } finally {
      setLoading(false);
    }
  }

  async function createSpec() {
    if (!selectedUseCaseId) {
      setStatus("Select a use case first.");
      return;
    }
    setLoading(true);
    setStatus("Creating prompt spec...");
    try {
      await createPromptSpec({
        use_case_id: selectedUseCaseId,
        output_schema_id: specSchemaId || null,
        instruction_blocks: [{ role: "system", text: "Be concise and factual." }],
        tool_policy: {},
        rag_policy: {},
      });
      await loadPromptSpecs(selectedUseCaseId);
      setStatus("Prompt spec created.");
    } catch (error) {
      setStatus(String(error));
    } finally {
      setLoading(false);
    }
  }

  async function createVersion() {
    if (!selectedPromptSpecId) {
      setStatus("Select a prompt spec first.");
      return;
    }
    setLoading(true);
    setStatus("Creating prompt version...");
    try {
      const variables = versionVariables
        .split(",")
        .map((item) => item.trim())
        .filter((item) => item.length > 0);
      await createPromptVersion({
        prompt_spec_id: selectedPromptSpecId,
        semantic_version: versionSemver,
        text_template: versionTemplate,
        variables,
      });
      await loadPromptVersions(selectedPromptSpecId);
      setStatus("Prompt version created.");
    } catch (error) {
      setStatus(String(error));
    } finally {
      setLoading(false);
    }
  }

  async function runPrompt() {
    if (!selectedPromptVersionId) {
      setStatus("Select a prompt version first.");
      return;
    }
    setLoading(true);
    setStatus("Executing prompt run...");
    try {
      const inputs = parseJsonObject(runInputsText);
      const params_json = parseOptionalModelParams(modelParamsText);
      await executePromptRun({
        prompt_version_id: selectedPromptVersionId,
        inputs,
        model_provider: selectedModelProvider || null,
        model_name: selectedModelName || null,
        params_json,
      });
      await loadPromptRuns(selectedPromptVersionId);
      setStatus("Prompt run created.");
    } catch (error) {
      setStatus(String(error));
    } finally {
      setLoading(false);
    }
  }

  async function renderCurrentPrompt() {
    if (!selectedPromptVersionId) {
      setStatus("Select a prompt version first.");
      return;
    }
    setLoading(true);
    setStatus("Rendering prompt...");
    try {
      const inputs = parseJsonObject(runInputsText);
      const rendered = await renderPrompt(selectedPromptVersionId, { inputs });
      setRenderedPrompt(rendered.rendered_prompt);
      setStatus("Rendered prompt ready.");
    } catch (error) {
      setStatus(String(error));
    } finally {
      setLoading(false);
    }
  }

  async function validateCurrentOutput() {
    if (!selectedPromptVersionId) {
      setStatus("Select a prompt version first.");
      return;
    }
    setLoading(true);
    setStatus("Validating structured output...");
    try {
      const outputPayload = parseJsonObject(validationPayload);
      const result = await validateOutput(selectedPromptVersionId, { output_payload: outputPayload });
      setValidationResult(JSON.stringify(result, null, 2));
      setStatus("Output validated.");
    } catch (error) {
      setStatus(String(error));
    } finally {
      setLoading(false);
    }
  }

  async function openEvaluation() {
    if (!selectedUseCaseId) {
      setStatus("Select a use case first.");
      return;
    }
    setLoading(true);
    setStatus("Loading evaluation workspace...");
    try {
      await Promise.all([loadPromptSpecs(selectedUseCaseId), loadEvalSuites(selectedUseCaseId)]);
      setStage("evaluate");
      setStatus("Evaluation workspace loaded.");
    } catch (error) {
      setStatus(String(error));
    } finally {
      setLoading(false);
    }
  }

  async function createSuite() {
    if (!selectedUseCaseId) {
      setStatus("Select a use case first.");
      return;
    }
    setLoading(true);
    setStatus("Creating evaluation suite...");
    try {
      const cases = normalizeEvalCases(parseJsonArray(evalCasesText));
      const metrics = parseJsonArray(evalMetricsText);
      await createEvalSuite({
        use_case_id: selectedUseCaseId,
        name: evalSuiteName,
        dataset_ref: evalDatasetRef,
        cases_json: cases,
        metric_defs_json: metrics,
        judge_config_json: {},
      });
      await loadEvalSuites(selectedUseCaseId);
      setStatus("Evaluation suite created.");
    } catch (error) {
      setStatus(String(error));
    } finally {
      setLoading(false);
    }
  }

  async function runSuiteEvaluation() {
    if (!selectedEvalSuiteId || !selectedPromptVersionId) {
      setStatus("Select eval suite and prompt version first.");
      return;
    }
    setLoading(true);
    setStatus("Running evaluation...");
    try {
      const params_json = parseOptionalModelParams(modelParamsText);
      const run = await runEvaluation({
        eval_suite_id: selectedEvalSuiteId,
        prompt_version_id: selectedPromptVersionId,
        model_provider: selectedModelProvider || null,
        model_name: selectedModelName || null,
        params_json,
      });
      setLatestEvaluationRunId(run.id);
      const results = await listEvaluationResults(run.id);
      setEvaluationResults(results);
      setStatus("Evaluation completed.");
    } catch (error) {
      setStatus(String(error));
    } finally {
      setLoading(false);
    }
  }

  async function runOptimization() {
    if (!selectedPromptSpecId || !selectedEvalSuiteId) {
      setStatus("Select prompt spec and eval suite first.");
      return;
    }
    setLoading(true);
    setStatus("Running optimization workflow...");
    try {
      const params_json = parseOptionalModelParams(modelParamsText);
      const result = await optimizePrompt({
        prompt_spec_id: selectedPromptSpecId,
        eval_suite_id: selectedEvalSuiteId,
        base_prompt_version_id: selectedPromptVersionId || null,
        candidate_count: 2,
        min_overall_score: 0.7,
        model_provider: selectedModelProvider || null,
        model_name: selectedModelName || null,
        params_json,
      });
      setOptimizeResult(JSON.stringify(result, null, 2));
      await loadPromptVersions(selectedPromptSpecId);
      setStatus("Optimization completed.");
    } catch (error) {
      setStatus(String(error));
    } finally {
      setLoading(false);
    }
  }

  async function openHitl() {
    setLoading(true);
    setStatus("Loading HITL review queue...");
    try {
      if (selectedUseCaseId) {
        await Promise.all([loadPromptSpecs(selectedUseCaseId), loadEvalSuites(selectedUseCaseId)]);
      }
      const minScore = Number(reviewMinScore);
      const [items, events] = await Promise.all([
        getReviewQueue({ min_score: minScore, limit: 50 }),
        listFeedbackEvents({ prompt_spec_id: selectedPromptSpecId || undefined, limit: 50 }),
      ]);
      setReviewQueue(items);
      setFeedbackEvents(
        events.map((item) => ({
          id: item.id,
          decision: item.decision,
          rating: item.rating,
          run_id: item.run_id,
          created_at: item.created_at,
        })),
      );
      setSelectedQueueRunId(items[0]?.run_id ?? "");
      setStage("hitl");
      setStatus("HITL queue loaded.");
    } catch (error) {
      setStatus(String(error));
    } finally {
      setLoading(false);
    }
  }

  async function submitFeedback() {
    if (!selectedQueueRunId) {
      setStatus("Select a queue item first.");
      return;
    }
    setLoading(true);
    setStatus("Submitting feedback...");
    try {
      const rating = Number(feedbackRating);
      const feedback = await createFeedbackEvent({
        run_id: selectedQueueRunId,
        user_id: "reviewer-demo",
        rating: Number.isFinite(rating) ? rating : null,
        correction_text: feedbackCorrection || null,
        decision: feedbackDecision || null,
        failure_tags: [],
        review_notes: feedbackNotes || null,
        context_json: {},
      });
      setFeedbackResult(JSON.stringify(feedback, null, 2));
      await openHitl();
      setStatus("Feedback submitted.");
    } catch (error) {
      setStatus(String(error));
    } finally {
      setLoading(false);
    }
  }

  async function runHitlOptimization() {
    if (!selectedPromptSpecId || !selectedEvalSuiteId) {
      setStatus("Select prompt spec and eval suite first.");
      return;
    }
    setLoading(true);
    setStatus("Running optimize-from-feedback...");
    try {
      const params_json = parseOptionalModelParams(modelParamsText);
      const result = await optimizeFromFeedback({
        prompt_spec_id: selectedPromptSpecId,
        eval_suite_id: selectedEvalSuiteId,
        candidate_count: 2,
        model_provider: selectedModelProvider || null,
        model_name: selectedModelName || null,
        params_json,
      });
      setHitlOptimizeResult(JSON.stringify(result, null, 2));
      await loadPromptVersions(selectedPromptSpecId);
      setStatus("HITL optimization completed.");
    } catch (error) {
      setStatus(String(error));
    } finally {
      setLoading(false);
    }
  }

  async function setSelectedVersionStatus(status: "draft" | "candidate" | "promoted") {
    if (!selectedPromptVersionId) {
      setStatus("Select a prompt version first.");
      return;
    }
    setLoading(true);
    setStatus(`Updating prompt version status to ${status}...`);
    try {
      await updatePromptVersionStatus(selectedPromptVersionId, { status });
      if (selectedPromptSpecId) {
        await loadPromptVersions(selectedPromptSpecId);
      }
      setStatus(`Prompt version marked as ${status}.`);
    } catch (error) {
      setStatus(String(error));
    } finally {
      setLoading(false);
    }
  }

  const workspaceSummary = useMemo(() => {
    if (!workspace) {
      return "No workspace loaded yet.";
    }
    return JSON.stringify(workspace, null, 2);
  }, [workspace]);

  return (
    <main className="shell">
      <div className="topbar">
        <div className="brand">PromptOps Studio (React MVP)</div>
        <div className="pill">API Base: {API_BASE_URL}</div>
      </div>

      <section className="page-grid">
        <aside className="nav">
          <h4>MVP App</h4>
          <button className={stage === "intake" ? "active" : ""} onClick={() => setStage("intake")}>Intake</button>
          <button className={stage === "workspace" ? "active" : ""} onClick={() => setStage("workspace")}>Workspace</button>
          <button className={stage === "prompt" ? "active" : ""} onClick={() => setStage("prompt")}>Prompt Studio</button>
          <button className={stage === "evaluate" ? "active" : ""} onClick={() => setStage("evaluate")}>Evaluate</button>
          <button className={stage === "hitl" ? "active" : ""} onClick={() => setStage("hitl")}>HITL</button>
        </aside>

        <div className="content">
          <article className="panel">
            <h1 className="title">MVP Frontend (F1 to F5)</h1>
            <p className="sub">Intake, prompt authoring, evaluation, optimization, and HITL feedback loop.</p>
          </article>

          <article className="panel cards-2">
            <section className="card stack">
              <h3>Model Runtime</h3>
              <p className="meta">Used by prompt runs, evaluations, and optimization workflows.</p>
              <select
                className="input"
                value={selectedModelProvider}
                onChange={(e) => setSelectedModelProvider(e.target.value)}
              >
                <option value="mock">mock</option>
                <option value="local_gguf">local_gguf</option>
                <option value="ollama">ollama</option>
                <option value="openai">openai</option>
                <option value="gemini">gemini</option>
                <option value="bedrock">bedrock</option>
              </select>
              <input
                className="input"
                value={selectedModelName}
                onChange={(e) => setSelectedModelName(e.target.value)}
                placeholder="model name (e.g. gpt-4o-mini, gemini-1.5-flash)"
              />
            </section>
            <section className="card stack">
              <h3>Model Params JSON</h3>
              <p className="meta">Optional provider-specific kwargs, passed through as-is.</p>
              <textarea
                className="textarea"
                value={modelParamsText}
                onChange={(e) => setModelParamsText(e.target.value)}
              />
            </section>
          </article>

          {stage === "intake" && (
            <article className="panel cards-2">
              <section className="card stack">
                <h3>Quick Bootstrap</h3>
                <p className="meta">Creates default use case + output schema + generated prompt in one flow.</p>
                <button className="btn primary" onClick={runIntakeBootstrap} disabled={loading}>
                  {loading ? "Working..." : "Run Intake Bootstrap"}
                </button>
              </section>

              <section className="card stack">
                <h3>Use Case Selection</h3>
                <select
                  className="input"
                  value={selectedUseCaseId}
                  onChange={(e) => setSelectedUseCaseId(e.target.value)}
                >
                  <option value="">Select use case</option>
                  {useCases.map((item) => (
                    <option key={item.id} value={item.id}>
                      {item.name}
                    </option>
                  ))}
                </select>
                <div className="btns">
                  <button
                    className="btn secondary"
                    disabled={!selectedUseCaseId || loading}
                    onClick={async () => {
                      setLoading(true);
                      try {
                        await loadWorkspace(selectedUseCaseId);
                        setStatus("Workspace hydrated.");
                      } catch (error) {
                        setStatus(String(error));
                      } finally {
                        setLoading(false);
                      }
                    }}
                  >
                    Hydrate Workspace
                  </button>
                  <button className="btn secondary" disabled={loading} onClick={refreshUseCases}>
                    Refresh Use Cases
                  </button>
                </div>
              </section>
            </article>
          )}

          {stage === "workspace" && (
            <article className="panel">
              <h3>Workspace Snapshot</h3>
              <p className="meta">Backed by `GET /use-cases/{'{id}'}/workspace`.</p>
              <div className="code">{workspaceSummary}</div>
              <div className="btns">
                <button className="btn primary" disabled={!selectedUseCaseId || loading} onClick={hydratePromptStudio}>
                  Open Prompt Studio
                </button>
                <button className="btn secondary" disabled={!selectedUseCaseId || loading} onClick={openEvaluation}>
                  Open Evaluation
                </button>
                <button className="btn secondary" disabled={loading} onClick={openHitl}>
                  Open HITL
                </button>
              </div>
            </article>
          )}

          {stage === "prompt" && (
            <>
              <article className="panel cards-2">
                <section className="card stack">
                  <h3>1. Prompt Specs</h3>
                  <p className="meta">Create and list prompt specs for selected use case.</p>
                  <select className="input" value={specSchemaId} onChange={(e) => setSpecSchemaId(e.target.value)}>
                    <option value="">No output schema</option>
                    {outputSchemas.map((item) => (
                      <option key={item.id} value={item.id}>
                        {item.name} ({item.version})
                      </option>
                    ))}
                  </select>
                  <button className="btn secondary" onClick={createSpec} disabled={!selectedUseCaseId || loading}>
                    Create Prompt Spec
                  </button>
                  <select
                    className="input"
                    value={selectedPromptSpecId}
                    onChange={(e) => {
                      const nextId = e.target.value;
                      setSelectedPromptSpecId(nextId);
                      if (nextId) {
                        void loadPromptVersions(nextId);
                      }
                    }}
                  >
                    <option value="">Select prompt spec</option>
                    {promptSpecs.map((item) => (
                      <option key={item.id} value={item.id}>
                        {item.id}
                      </option>
                    ))}
                  </select>
                </section>

                <section className="card stack">
                  <h3>2. Prompt Versions</h3>
                  <p className="meta">Create versions with template variables.</p>
                  <input
                    className="input"
                    value={versionSemver}
                    onChange={(e) => setVersionSemver(e.target.value)}
                    placeholder="semantic version"
                  />
                  <input
                    className="input"
                    value={versionVariables}
                    onChange={(e) => setVersionVariables(e.target.value)}
                    placeholder="variables csv"
                  />
                  <textarea
                    className="textarea"
                    value={versionTemplate}
                    onChange={(e) => setVersionTemplate(e.target.value)}
                  />
                  <button className="btn secondary" onClick={createVersion} disabled={!selectedPromptSpecId || loading}>
                    Create Prompt Version
                  </button>
                  <select
                    className="input"
                    value={selectedPromptVersionId}
                    onChange={(e) => {
                      const nextId = e.target.value;
                      setSelectedPromptVersionId(nextId);
                      if (nextId) {
                        void loadPromptRuns(nextId);
                      } else {
                        setPromptRuns([]);
                      }
                    }}
                  >
                    <option value="">Select prompt version</option>
                    {promptVersions.map((item) => (
                      <option key={item.id} value={item.id}>
                        {item.semantic_version} | {item.status}
                      </option>
                    ))}
                  </select>
                </section>
              </article>

              <article className="panel cards-2">
                <section className="card stack">
                  <h3>3. Render and Run</h3>
                  <p className="meta">Render template with inputs and execute model run.</p>
                  <textarea className="textarea" value={runInputsText} onChange={(e) => setRunInputsText(e.target.value)} />
                  <div className="btns">
                    <button className="btn secondary" onClick={renderCurrentPrompt} disabled={!selectedPromptVersionId || loading}>
                      Render Prompt
                    </button>
                    <button className="btn primary" onClick={runPrompt} disabled={!selectedPromptVersionId || loading}>
                      Execute Run
                    </button>
                  </div>
                  <div className="code">{renderedPrompt || "Rendered prompt will appear here."}</div>
                </section>

                <section className="card stack">
                  <h3>4. Validate Output</h3>
                  <p className="meta">Validate output payload against linked output schema.</p>
                  <textarea
                    className="textarea"
                    value={validationPayload}
                    onChange={(e) => setValidationPayload(e.target.value)}
                  />
                  <button className="btn secondary" onClick={validateCurrentOutput} disabled={!selectedPromptVersionId || loading}>
                    Validate Output
                  </button>
                  <div className="code">{validationResult || "Validation result will appear here."}</div>
                </section>
              </article>

              <article className="panel">
                <h3>Recent Prompt Runs</h3>
                <table className="table">
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Model</th>
                      <th>Output</th>
                      <th>Created</th>
                    </tr>
                  </thead>
                  <tbody>
                    {promptRuns.length === 0 && (
                      <tr>
                        <td colSpan={4}>No runs yet.</td>
                      </tr>
                    )}
                    {promptRuns.map((run) => (
                      <tr key={run.id}>
                        <td>{run.id.slice(0, 8)}</td>
                        <td>{run.model_provider}/{run.model_name}</td>
                        <td>{(run.output_text ?? "").slice(0, 80)}</td>
                        <td>{new Date(run.created_at).toLocaleString()}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </article>
            </>
          )}

          {stage === "evaluate" && (
            <>
              <article className="panel cards-2">
                <section className="card stack">
                  <h3>1. Evaluation Suite</h3>
                  <input className="input" value={evalSuiteName} onChange={(e) => setEvalSuiteName(e.target.value)} placeholder="suite name" />
                  <input className="input" value={evalDatasetRef} onChange={(e) => setEvalDatasetRef(e.target.value)} placeholder="dataset ref" />
                  <textarea className="textarea" value={evalCasesText} onChange={(e) => setEvalCasesText(e.target.value)} />
                  <textarea className="textarea" value={evalMetricsText} onChange={(e) => setEvalMetricsText(e.target.value)} />
                  <div className="btns">
                    <button className="btn secondary" disabled={!selectedUseCaseId || loading} onClick={createSuite}>Create Eval Suite</button>
                    <button className="btn secondary" disabled={!selectedUseCaseId || loading} onClick={() => selectedUseCaseId && loadEvalSuites(selectedUseCaseId)}>Refresh Suites</button>
                  </div>
                </section>

                <section className="card stack">
                  <h3>2. Run and Optimize</h3>
                  <select className="input" value={selectedEvalSuiteId} onChange={(e) => setSelectedEvalSuiteId(e.target.value)}>
                    <option value="">Select eval suite</option>
                    {evalSuites.map((suite) => (
                      <option key={suite.id} value={suite.id}>{suite.name}</option>
                    ))}
                  </select>
                  <select className="input" value={selectedPromptVersionId} onChange={(e) => setSelectedPromptVersionId(e.target.value)}>
                    <option value="">Select prompt version</option>
                    {promptVersions.map((item) => (
                      <option key={item.id} value={item.id}>{item.semantic_version} | {item.status}</option>
                    ))}
                  </select>
                  <div className="btns">
                    <button className="btn primary" disabled={!selectedEvalSuiteId || !selectedPromptVersionId || loading} onClick={runSuiteEvaluation}>Run Evaluation</button>
                    <button className="btn secondary" disabled={!selectedEvalSuiteId || !selectedPromptSpecId || loading} onClick={runOptimization}>Optimize Prompt</button>
                  </div>
                  <div className="code">{optimizeResult || "Optimization result will appear here."}</div>
                </section>
              </article>

              <article className="panel">
                <h3>Evaluation Results</h3>
                <p className="meta">Latest run: {latestEvaluationRunId || "none"}</p>
                <table className="table">
                  <thead>
                    <tr>
                      <th>Metric</th>
                      <th>Score</th>
                      <th>Confidence</th>
                      <th>Tags</th>
                    </tr>
                  </thead>
                  <tbody>
                    {evaluationResults.length === 0 && (
                      <tr>
                        <td colSpan={4}>No evaluation results yet.</td>
                      </tr>
                    )}
                    {evaluationResults.map((item) => (
                      <tr key={item.id}>
                        <td>{item.metric_name}</td>
                        <td>{item.score}</td>
                        <td>{item.confidence ?? ""}</td>
                        <td>{item.failure_tags.join(", ")}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                <div className="btns" style={{ marginTop: 12 }}>
                  <button
                    className="btn secondary"
                    disabled={!selectedPromptVersionId || loading}
                    onClick={() => setSelectedVersionStatus("candidate")}
                  >
                    Mark Candidate
                  </button>
                  <button
                    className="btn secondary"
                    disabled={!selectedPromptVersionId || loading}
                    onClick={() => setSelectedVersionStatus("draft")}
                  >
                    Mark Draft
                  </button>
                  <button
                    className="btn primary"
                    disabled={!selectedPromptVersionId || loading}
                    onClick={() => setSelectedVersionStatus("promoted")}
                  >
                    Promote Selected Version
                  </button>
                </div>
              </article>
            </>
          )}

          {stage === "hitl" && (
            <>
              <article className="panel cards-2">
                <section className="card stack">
                  <h3>1. Review Queue</h3>
                  <input className="input" value={reviewMinScore} onChange={(e) => setReviewMinScore(e.target.value)} placeholder="min score" />
                  <button className="btn secondary" disabled={loading} onClick={openHitl}>Load Queue</button>
                  <select className="input" value={selectedQueueRunId} onChange={(e) => setSelectedQueueRunId(e.target.value)}>
                    <option value="">Select run</option>
                    {reviewQueue.map((item) => (
                      <option key={item.run_id} value={item.run_id}>
                        {item.run_id.slice(0, 8)} | {item.metric_name}={item.score}
                      </option>
                    ))}
                  </select>
                </section>

                <section className="card stack">
                  <h3>2. Submit Feedback</h3>
                  <select className="input" value={feedbackDecision} onChange={(e) => setFeedbackDecision(e.target.value)}>
                    <option value="approve">approve</option>
                    <option value="revise">revise</option>
                    <option value="reject">reject</option>
                    <option value="escalate">escalate</option>
                  </select>
                  <input className="input" value={feedbackRating} onChange={(e) => setFeedbackRating(e.target.value)} placeholder="rating 1-5" />
                  <textarea className="textarea" value={feedbackCorrection} onChange={(e) => setFeedbackCorrection(e.target.value)} placeholder="correction text" />
                  <textarea className="textarea" value={feedbackNotes} onChange={(e) => setFeedbackNotes(e.target.value)} placeholder="review notes" />
                  <button className="btn primary" disabled={!selectedQueueRunId || loading} onClick={submitFeedback}>Submit Feedback</button>
                  <div className="code">{feedbackResult || "Feedback response will appear here."}</div>
                </section>
              </article>

              <article className="panel">
                <h3>3. Optimize From Feedback</h3>
                <div className="btns">
                  <button className="btn secondary" disabled={!selectedPromptSpecId || !selectedEvalSuiteId || loading} onClick={runHitlOptimization}>
                    Run Optimize From Feedback
                  </button>
                </div>
                <div className="code">{hitlOptimizeResult || "HITL optimization result will appear here."}</div>
              </article>

              <article className="panel">
                <h3>Queue Items</h3>
                <table className="table">
                  <thead>
                    <tr>
                      <th>Run</th>
                      <th>Metric</th>
                      <th>Score</th>
                      <th>Output</th>
                    </tr>
                  </thead>
                  <tbody>
                    {reviewQueue.length === 0 && (
                      <tr>
                        <td colSpan={4}>No review items.</td>
                      </tr>
                    )}
                    {reviewQueue.map((item) => (
                      <tr key={item.run_id}>
                        <td>{item.run_id.slice(0, 8)}</td>
                        <td>{item.metric_name}</td>
                        <td>{item.score}</td>
                        <td>{(item.output_text ?? "").slice(0, 80)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </article>

              <article className="panel">
                <h3>Feedback Events</h3>
                <table className="table">
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Decision</th>
                      <th>Rating</th>
                      <th>Run</th>
                      <th>Created</th>
                    </tr>
                  </thead>
                  <tbody>
                    {feedbackEvents.length === 0 && (
                      <tr>
                        <td colSpan={5}>No feedback events yet.</td>
                      </tr>
                    )}
                    {feedbackEvents.map((item) => (
                      <tr key={item.id}>
                        <td>{item.id.slice(0, 8)}</td>
                        <td>{item.decision ?? ""}</td>
                        <td>{item.rating ?? ""}</td>
                        <td>{item.run_id ? item.run_id.slice(0, 8) : ""}</td>
                        <td>{new Date(item.created_at).toLocaleString()}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </article>
            </>
          )}

          <article className="panel">
            <h3>Status</h3>
            <div className="code">{status}</div>
          </article>
        </div>
      </section>
    </main>
  );
}
