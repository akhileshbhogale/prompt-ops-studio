import { useEffect, useMemo, useState } from "react";

import {
  API_BASE_URL,
  WorkspaceSnapshot,
  createOutputSchema,
  createUseCase,
  generatePrompt,
  getWorkspace,
  listUseCases,
} from "./api";

type Stage = "intake" | "workspace" | "next";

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
  const [status, setStatus] = useState<string>("Ready.");
  const [loading, setLoading] = useState<boolean>(false);

  useEffect(() => {
    void refreshUseCases();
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

  async function runIntakeBootstrap() {
    setLoading(true);
    setStatus("Creating use case, schema, and generated prompt...");
    try {
      const useCase = await createUseCase(DEFAULT_USE_CASE);
      const schema = await createOutputSchema(DEFAULT_SCHEMA);
      await generatePrompt({ use_case_id: useCase.id, output_schema_id: schema.id });
      setSelectedUseCaseId(useCase.id);
      await refreshUseCases();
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
          <button className={stage === "next" ? "active" : ""} onClick={() => setStage("next")}>Prompt/Eval/HITL (Next)</button>
        </aside>

        <div className="content">
          <article className="panel">
            <h1 className="title">MVP Frontend (F1/F2)</h1>
            <p className="sub">React app foundation with intake and workspace hydration backed by live APIs.</p>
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
            <article className="panel">
              <h3>Workspace Snapshot</h3>
              <p className="meta">Backed by `GET /use-cases/{'{id}'}/workspace`.</p>
              <div className="code">{workspaceSummary}</div>
            </article>
          )}

          {stage === "next" && (
            <article className="panel">
              <h3>Next Features</h3>
              <p className="meta">Prompt studio, evaluation, and HITL flows will be implemented in upcoming features.</p>
            </article>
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
