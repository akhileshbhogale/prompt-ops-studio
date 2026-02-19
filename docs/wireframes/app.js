(function () {
  const STATE_KEY = "pes_demo_state_v1";
  const API_BASE_KEY = "pes_demo_api_base";

  function safeParse(text, fallback) {
    try {
      return JSON.parse(text);
    } catch (_error) {
      return fallback;
    }
  }

  function getApiBase() {
    return localStorage.getItem(API_BASE_KEY) || "http://localhost:8000";
  }

  function setApiBase(value) {
    localStorage.setItem(API_BASE_KEY, value.trim());
  }

  function getState() {
    return safeParse(localStorage.getItem(STATE_KEY) || "{}", {});
  }

  function mergeState(partial) {
    const current = getState();
    const next = { ...current, ...partial };
    localStorage.setItem(STATE_KEY, JSON.stringify(next));
    return next;
  }

  function setState(next) {
    localStorage.setItem(STATE_KEY, JSON.stringify(next || {}));
    return getState();
  }

  function clearState() {
    localStorage.removeItem(STATE_KEY);
    localStorage.removeItem(API_BASE_KEY);
  }

  function shortId(value) {
    if (!value || typeof value !== "string") {
      return value;
    }
    return value.length > 8 ? value.slice(0, 8) : value;
  }

  function pretty(value) {
    return JSON.stringify(value, null, 2);
  }

  async function request(path, options) {
    const response = await fetch(getApiBase() + path, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...(options && options.headers ? options.headers : {}),
      },
    });

    const text = await response.text();
    const body = text ? safeParse(text, text) : null;
    if (!response.ok) {
      const detail =
        typeof body === "string"
          ? body
          : body && body.detail
            ? JSON.stringify(body.detail)
            : JSON.stringify(body);
      throw new Error(`HTTP ${response.status}: ${detail}`);
    }
    return body;
  }

  async function hydrateWorkspace(useCaseId) {
    if (!useCaseId) {
      return getState();
    }
    const workspace = await request(`/use-cases/${useCaseId}/workspace`);
    const merged = mergeState({
      use_case_id: workspace.use_case && workspace.use_case.id,
      prompt_spec_id: workspace.latest_prompt_spec && workspace.latest_prompt_spec.id,
      prompt_version_id: workspace.latest_prompt_version && workspace.latest_prompt_version.id,
      semantic_version:
        workspace.latest_prompt_version && workspace.latest_prompt_version.semantic_version,
      run_id: workspace.latest_model_run && workspace.latest_model_run.id,
      eval_suite_id: workspace.latest_eval_suite && workspace.latest_eval_suite.id,
      evaluation_run_id: workspace.latest_evaluation_run && workspace.latest_evaluation_run.id,
    });
    return { ...merged, _workspace: workspace };
  }

  function bindApiBase(inputId, testBtnId, statusId) {
    const input = document.getElementById(inputId);
    const testBtn = document.getElementById(testBtnId);
    const status = document.getElementById(statusId);
    if (!input || !testBtn || !status) {
      return;
    }

    input.value = getApiBase();
    testBtn.addEventListener("click", async () => {
      setApiBase(input.value);
      try {
        const health = await request("/health/livez");
        status.textContent = `Connected: ${pretty(health)}`;
      } catch (error) {
        status.textContent = String(error);
      }
    });
  }

  window.PESDemo = {
    getApiBase,
    setApiBase,
    getState,
    setState,
    clearState,
    mergeState,
    shortId,
    pretty,
    request,
    hydrateWorkspace,
    bindApiBase,
  };
})();
