import { useEffect, useMemo, useState } from "react";

import {
  API_BASE_URL,
  PromptRun,
  PromptSpec,
  PromptVersion,
  WorkspaceSnapshot,
  createPromptSpec,
  createPromptVersion,
  createOutputSchema,
  createUseCase,
  executePromptRun,
  generatePrompt,
  getWorkspace,
  listOutputSchemas,
  listPromptRuns,
  listPromptSpecs,
  listPromptVersions,
  listUseCases,
  renderPrompt,
  validateOutput,
} from "./api";

type Stage = "intake" | "workspace" | "prompt";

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

export function App() {
  const [stage, setStage] = useState<Stage>("intake");
  const [useCases, setUseCases] = useState<Array<{ id: string; name: string }>>([]);
  const [selectedUseCaseId, setSelectedUseCaseId] = useState<string>("");
  const [workspace, setWorkspace] = useState<WorkspaceSnapshot | null>(null);
  const [outputSchemas, setOutputSchemas] = useState<Array<{ id: string; name: string; version: string }>>(
    [],
  );
  const [promptSpecs, setPromptSpecs] = useState<PromptSpec[]>([]);
  const [selectedPromptSpecId, setSelectedPromptSpecId] = useState<string>("");
  const [promptVersions, setPromptVersions] = useState<PromptVersion[]>([]);
  const [selectedPromptVersionId, setSelectedPromptVersionId] = useState<string>("");
  const [promptRuns, setPromptRuns] = useState<PromptRun[]>([]);
  const [status, setStatus] = useState<string>("Ready.");
  const [loading, setLoading] = useState<boolean>(false);
  const [specSchemaId, setSpecSchemaId] = useState<string>("");
  const [versionSemver, setVersionSemver] = useState<string>("0.0.1");
  const [versionTemplate, setVersionTemplate] = useState<string>(
    "You are an expert assistant.\nUser question: {{question}}\nReturn a concise answer.",
  );
  const [versionVariables, setVersionVariables] = useState<string>("question");
  const [runInputsText, setRunInputsText] = useState<string>('{"question":"What is medallion architecture?"}');
  const [renderedPrompt, setRenderedPrompt] = useState<string>("");
  const [validationPayload, setValidationPayload] = useState<string>(
    '{"answer":"Medallion architecture is a layered data design.","examples":["bronze/silver/gold"],"confidence":0.82}',
  );
  const [validationResult, setValidationResult] = useState<string>("");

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

  async function runIntakeBootstrap() {
    setLoading(true);
    setStatus("Creating use case, schema, and generated prompt...");
    try {
      const useCase = await createUseCase(DEFAULT_USE_CASE);
      const schema = await createOutputSchema(DEFAULT_SCHEMA);
      await generatePrompt({ use_case_id: useCase.id, output_schema_id: schema.id });
      setSelectedUseCaseId(useCase.id);
      await refreshUseCases();
      await refreshOutputSchemas();
      await loadWorkspace(useCase.id);
      setStage("workspace");
      setStatus("Intake bootstrap complete.");
    } catch (error) {
      setStatus(String(error));
    } finally {
      setLoading(false);
    }
  }

  async function loadWorkspace(useCaseId: string) {
    if (!useCaseId) {
      setStatus("Select a use case first.");
      return;
    }
    setLoading(true);
    setStatus("Loading workspace snapshot...");
    try {
      const snapshot = await getWorkspace(useCaseId);
      setWorkspace(snapshot);
      setStatus("Workspace hydrated.");
    } catch (error) {
      setStatus(String(error));
    } finally {
      setLoading(false);
    }
  }

  async function loadPromptSpecs(useCaseId: string) {
    const specs = await listPromptSpecs(useCaseId);
    setPromptSpecs(specs);
    const firstSpecId = specs[0]?.id ?? "";
    setSelectedPromptSpecId(firstSpecId);
    if (firstSpecId) {
      await loadPromptVersions(firstSpecId);
    } else {
      setPromptVersions([]);
      setSelectedPromptVersionId("");
      setPromptRuns([]);
    }
  }

  async function loadPromptVersions(promptSpecId: string) {
    const versions = await listPromptVersions(promptSpecId);
    setPromptVersions(versions);
    const firstVersionId = versions[0]?.id ?? "";
    setSelectedPromptVersionId(firstVersionId);
    if (firstVersionId) {
      await loadPromptRuns(firstVersionId);
    } else {
      setPromptRuns([]);
    }
  }

  async function loadPromptRuns(promptVersionId: string) {
    const runs = await listPromptRuns(promptVersionId);
    setPromptRuns(runs);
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

  function parseJsonText(text: string): Record<string, unknown> {
    const parsed = JSON.parse(text);
    if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
      throw new Error("JSON payload must be an object.");
    }
    return parsed as Record<string, unknown>;
  }

  async function runPrompt() {
    if (!selectedPromptVersionId) {
      setStatus("Select a prompt version first.");
      return;
    }
    setLoading(true);
    setStatus("Executing prompt run...");
    try {
      const inputs = parseJsonText(runInputsText);
      await executePromptRun({
        prompt_version_id: selectedPromptVersionId,
        inputs,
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
      const inputs = parseJsonText(runInputsText);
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
      const outputPayload = parseJsonText(validationPayload);
      const result = await validateOutput(selectedPromptVersionId, { output_payload: outputPayload });
      setValidationResult(JSON.stringify(result, null, 2));
      setStatus("Output validated.");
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
        </aside>

        <div className="content">
          <article className="panel">
            <h1 className="title">MVP Frontend (F1/F3)</h1>
            <p className="sub">Use case intake, workspace hydration, and prompt studio backed by live APIs.</p>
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
                  <button className="btn secondary" disabled={!selectedUseCaseId || loading} onClick={() => loadWorkspace(selectedUseCaseId)}>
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
            <>
              <article className="panel">
                <h3>Workspace Snapshot</h3>
                <p className="meta">Backed by `GET /use-cases/{'{id}'}/workspace`.</p>
                <div className="code">{workspaceSummary}</div>
                <div className="btns">
                  <button
                    className="btn primary"
                    disabled={!selectedUseCaseId || loading}
                    onClick={hydratePromptStudio}
                  >
                    Open Prompt Studio
                  </button>
                </div>
              </article>
            </>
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
                        <td>
                          {run.model_provider}/{run.model_name}
                        </td>
                        <td>{(run.output_text ?? "").slice(0, 80)}</td>
                        <td>{new Date(run.created_at).toLocaleString()}</td>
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
