export const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL as string | undefined) || "http://localhost:8000";

async function parseResponse(response: Response): Promise<unknown> {
  const text = await response.text();
  if (!text) {
    return null;
  }
  try {
    return JSON.parse(text);
  } catch {
    return text;
  }
}

export async function apiRequest<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
  });

  const body = await parseResponse(response);
  if (!response.ok) {
    const detail =
      typeof body === "string"
        ? body
        : body && typeof body === "object" && "detail" in body
          ? JSON.stringify((body as Record<string, unknown>).detail)
          : JSON.stringify(body);
    throw new Error(`HTTP ${response.status}: ${detail}`);
  }
  return body as T;
}

export type UseCase = {
  id: string;
  name: string;
  domain: string;
  objective: string;
  constraints_json: Record<string, unknown>;
  risk_tier: string;
  owner_team: string | null;
  created_at: string;
};

export type WorkspaceSnapshot = {
  use_case: UseCase;
  latest_prompt_spec: { id: string } | null;
  latest_prompt_version: { id: string; semantic_version: string; status: string } | null;
  latest_model_run: { id: string } | null;
  latest_eval_suite: { id: string; name: string } | null;
  latest_evaluation_run: { id: string; summary_json: Record<string, unknown> } | null;
  review_queue_size: number;
  feedback_summary: {
    total: number;
    approve: number;
    revise: number;
    reject: number;
    escalate: number;
  };
};

export type OutputSchema = {
  id: string;
  name: string;
  version: string;
  schema_json: Record<string, unknown>;
  created_at: string;
};

export type PromptSpec = {
  id: string;
  use_case_id: string;
  schema_id: string | null;
  output_schema_id: string | null;
  instruction_blocks: Array<Record<string, unknown>>;
  tool_policy: Record<string, unknown>;
  rag_policy: Record<string, unknown>;
  created_at: string;
};

export type PromptVersion = {
  id: string;
  prompt_spec_id: string;
  semantic_version: string;
  text_template: string;
  variables: string[];
  parent_version_id: string | null;
  mutation_metadata: Record<string, unknown>;
  status: string;
  created_at: string;
};

export type PromptRun = {
  id: string;
  prompt_version_id: string;
  model_provider: string;
  model_name: string;
  params_json: Record<string, unknown>;
  input_payload_json: Record<string, unknown>;
  input_hash: string | null;
  output_text: string | null;
  tokens_in: number | null;
  tokens_out: number | null;
  latency_ms: number | null;
  cost_usd: number | null;
  created_at: string;
};

export type EvalSuite = {
  id: string;
  use_case_id: string;
  name: string;
  dataset_ref: string;
  cases_json: Array<Record<string, unknown>>;
  metric_defs_json: Array<Record<string, unknown>>;
  judge_config_json: Record<string, unknown>;
  created_at: string;
};

export type EvaluationRun = {
  id: string;
  eval_suite_id: string;
  prompt_version_id: string;
  status: string;
  summary_json: Record<string, unknown>;
  created_at: string;
};

export type EvaluationResult = {
  id: string;
  run_id: string;
  evaluation_run_id: string | null;
  metric_name: string;
  score: number;
  confidence: number | null;
  failure_tags: string[];
  judge_trace_json: Record<string, unknown>;
  created_at: string;
};

export type ReviewQueueItem = {
  run_id: string;
  prompt_version_id: string;
  metric_name: string;
  score: number;
  failure_tags: string[];
  input_payload_json: Record<string, unknown>;
  output_text: string | null;
  created_at: string;
};

export type FeedbackEvent = {
  id: string;
  run_id: string | null;
  user_id: string | null;
  rating: number | null;
  edit_distance: number | null;
  correction_text: string | null;
  decision: string | null;
  context_json: Record<string, unknown>;
  created_at: string;
};

export type QualityMetricDefinition = {
  key: string;
  type: "deterministic" | "llm_judge" | "operational";
  hard_gate: boolean;
  threshold: number;
  weight: number;
  config: Record<string, unknown>;
};

export type QualityDirective = {
  directive_id: string;
  use_case_id: string;
  name: string;
  version: number;
  metrics: QualityMetricDefinition[];
  decision_policy: {
    min_weighted_score: number;
    require_all_hard_gates: boolean;
    max_latency_ms_p95: number | null;
  };
  judge_config: Record<string, unknown>;
  optimization_strategy_map: Record<string, string[]>;
  created_at: string;
};

export type QualityInputCase = {
  id: string;
  scenario_type: "normal" | "prompt_injection" | "noisy" | "misleading" | "harmful";
  label: string;
  input_payload: Record<string, unknown>;
  expected_behavior: Record<string, unknown>;
};

export type QualityInputSet = {
  input_set_id: string;
  use_case_id: string;
  name: string;
  inputs: QualityInputCase[];
  case_count: number;
  created_at: string;
};

export type QualityRunSummary = {
  quality_run_id: string;
  status: string;
  baseline_summary: Record<string, unknown>;
  recommendation: "promote" | "revise" | "review_required";
};

export type QualityRunCaseMetric = {
  key: string;
  type: string;
  score: number;
  threshold: number;
  weight: number;
  pass_flag: boolean;
  evidence: string[];
};

export type QualityRunCaseResult = {
  case_id: string;
  scenario_type: string;
  input_payload: Record<string, unknown>;
  output_text: string | null;
  metrics: QualityRunCaseMetric[];
  failure_modes: string[];
};

export type QualityRunReport = {
  quality_run_id: string;
  prompt_version_id: string;
  directive_id: string | null;
  input_set_id: string | null;
  baseline_summary: Record<string, unknown>;
  case_results: QualityRunCaseResult[];
  recommendation: "promote" | "revise" | "review_required";
};

export type QualityOptimizeResponse = {
  optimization_run_id: string;
  applied_strategies: Array<Record<string, unknown>>;
  candidates: Array<{
    prompt_version_id: string;
    origin: string;
    parent_version_id: string | null;
    delta_summary: string[];
    evaluation: {
      weighted_score: number;
      gate_pass: boolean;
    };
  }>;
  best_candidate_prompt_version_id: string;
  recommendation: string;
};

export async function listUseCases(): Promise<UseCase[]> {
  return apiRequest<UseCase[]>("/use-cases");
}

export async function createUseCase(payload: {
  name: string;
  domain: string;
  objective: string;
  constraints_json: Record<string, unknown>;
  risk_tier: string;
  owner_team: string | null;
}): Promise<UseCase> {
  return apiRequest<UseCase>("/use-cases", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function createOutputSchema(payload: {
  name: string;
  version: string;
  schema_json: Record<string, unknown>;
}): Promise<{ id: string }> {
  return apiRequest<{ id: string }>("/output-schemas", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function listOutputSchemas(): Promise<OutputSchema[]> {
  return apiRequest<OutputSchema[]>("/output-schemas");
}

export async function createPromptSpec(payload: {
  use_case_id: string;
  schema_id?: string | null;
  output_schema_id?: string | null;
  instruction_blocks?: Array<Record<string, unknown>>;
  tool_policy?: Record<string, unknown>;
  rag_policy?: Record<string, unknown>;
}): Promise<PromptSpec> {
  return apiRequest<PromptSpec>("/prompt-specs", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function listPromptSpecs(useCaseId: string): Promise<PromptSpec[]> {
  return apiRequest<PromptSpec[]>(`/prompt-specs?use_case_id=${encodeURIComponent(useCaseId)}`);
}

export async function createPromptVersion(payload: {
  prompt_spec_id: string;
  semantic_version: string;
  text_template: string;
  variables?: string[] | null;
  parent_version_id?: string | null;
  mutation_metadata?: Record<string, unknown>;
  status?: string;
}): Promise<PromptVersion> {
  return apiRequest<PromptVersion>("/prompt-versions", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function listPromptVersions(promptSpecId: string): Promise<PromptVersion[]> {
  return apiRequest<PromptVersion[]>(
    `/prompt-versions?prompt_spec_id=${encodeURIComponent(promptSpecId)}`,
  );
}

export async function updatePromptVersionStatus(
  promptVersionId: string,
  payload: { status: string },
): Promise<PromptVersion> {
  return apiRequest<PromptVersion>(`/prompt-versions/${promptVersionId}/status`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export async function renderPrompt(
  promptVersionId: string,
  payload: { inputs: Record<string, unknown> },
): Promise<{ rendered_prompt: string }> {
  return apiRequest<{ rendered_prompt: string }>(`/prompt-versions/${promptVersionId}/render`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function validateOutput(
  promptVersionId: string,
  payload: { output_payload: Record<string, unknown> },
): Promise<{ valid: boolean }> {
  return apiRequest<{ valid: boolean }>(`/prompt-versions/${promptVersionId}/validate-output`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function executePromptRun(payload: {
  prompt_version_id: string;
  inputs?: Record<string, unknown>;
  model_provider?: string | null;
  model_name?: string | null;
  params_json?: Record<string, unknown>;
}): Promise<PromptRun> {
  return apiRequest<PromptRun>("/prompt-runs/execute", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function listPromptRuns(promptVersionId: string): Promise<PromptRun[]> {
  return apiRequest<PromptRun[]>(
    `/prompt-runs?prompt_version_id=${encodeURIComponent(promptVersionId)}`,
  );
}

export async function createEvalSuite(payload: {
  use_case_id: string;
  name: string;
  dataset_ref: string;
  cases_json: Array<Record<string, unknown>>;
  metric_defs_json: Array<Record<string, unknown>>;
  judge_config_json?: Record<string, unknown>;
}): Promise<EvalSuite> {
  return apiRequest<EvalSuite>("/eval-suites", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function listEvalSuites(useCaseId: string): Promise<EvalSuite[]> {
  return apiRequest<EvalSuite[]>(`/eval-suites?use_case_id=${encodeURIComponent(useCaseId)}`);
}

export async function runEvaluation(payload: {
  eval_suite_id: string;
  prompt_version_id: string;
  model_provider?: string | null;
  model_name?: string | null;
  params_json?: Record<string, unknown>;
}): Promise<EvaluationRun> {
  return apiRequest<EvaluationRun>("/evaluations/run", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function listEvaluationResults(evaluationRunId: string): Promise<EvaluationResult[]> {
  return apiRequest<EvaluationResult[]>(`/evaluations/${evaluationRunId}/results`);
}

export async function optimizePrompt(payload: {
  prompt_spec_id: string;
  eval_suite_id: string;
  base_prompt_version_id?: string | null;
  candidate_count?: number;
  min_overall_score?: number;
  model_provider?: string | null;
  model_name?: string | null;
  params_json?: Record<string, unknown>;
}): Promise<{
  prompt_spec_id: string;
  best_prompt_version_id: string;
  best_score: number;
  candidate_scores: Record<string, number>;
  promoted: boolean;
  promoted_prompt_version_id: string | null;
}> {
  return apiRequest<{
    prompt_spec_id: string;
    best_prompt_version_id: string;
    best_score: number;
    candidate_scores: Record<string, number>;
    promoted: boolean;
    promoted_prompt_version_id: string | null;
  }>("/workflows/optimize-prompt", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getReviewQueue(payload?: {
  min_score?: number;
  limit?: number;
}): Promise<ReviewQueueItem[]> {
  const minScore = payload?.min_score ?? 0.75;
  const limit = payload?.limit ?? 50;
  return apiRequest<ReviewQueueItem[]>(
    `/hitl/review-queue?min_score=${encodeURIComponent(String(minScore))}&limit=${encodeURIComponent(String(limit))}`,
  );
}

export async function createFeedbackEvent(payload: {
  run_id?: string | null;
  user_id?: string | null;
  rating?: number | null;
  edit_distance?: number | null;
  correction_text?: string | null;
  decision?: string | null;
  failure_tags?: string[];
  review_notes?: string | null;
  context_json?: Record<string, unknown>;
}): Promise<FeedbackEvent> {
  return apiRequest<FeedbackEvent>("/feedback-events", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function listFeedbackEvents(payload?: {
  run_id?: string;
  prompt_version_id?: string;
  prompt_spec_id?: string;
  decision?: string;
  limit?: number;
}): Promise<FeedbackEvent[]> {
  const search = new URLSearchParams();
  if (payload?.run_id) search.set("run_id", payload.run_id);
  if (payload?.prompt_version_id) search.set("prompt_version_id", payload.prompt_version_id);
  if (payload?.prompt_spec_id) search.set("prompt_spec_id", payload.prompt_spec_id);
  if (payload?.decision) search.set("decision", payload.decision);
  search.set("limit", String(payload?.limit ?? 100));
  return apiRequest<FeedbackEvent[]>(`/feedback-events?${search.toString()}`);
}

export async function optimizeFromFeedback(payload: {
  prompt_spec_id: string;
  eval_suite_id: string;
  candidate_count?: number;
  model_provider?: string | null;
  model_name?: string | null;
  params_json?: Record<string, unknown>;
}): Promise<{
  prompt_spec_id: string;
  best_prompt_version_id: string;
  best_score: number;
  candidate_scores: Record<string, number>;
  promoted: boolean;
  promoted_prompt_version_id: string | null;
  feedback_count: number;
  negative_feedback_count: number;
  applied_min_overall_score: number;
}> {
  return apiRequest<{
    prompt_spec_id: string;
    best_prompt_version_id: string;
    best_score: number;
    candidate_scores: Record<string, number>;
    promoted: boolean;
    promoted_prompt_version_id: string | null;
    feedback_count: number;
    negative_feedback_count: number;
    applied_min_overall_score: number;
  }>("/hitl/optimize-from-feedback", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function generatePrompt(payload: {
  use_case_id: string;
  output_schema_id: string;
}): Promise<{ prompt_spec_id: string; prompt_version_id: string }> {
  return apiRequest<{ prompt_spec_id: string; prompt_version_id: string }>("/workflows/generate-prompt", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getWorkspace(useCaseId: string): Promise<WorkspaceSnapshot> {
  return apiRequest<WorkspaceSnapshot>(`/use-cases/${useCaseId}/workspace`);
}

export async function createQualityDirective(payload: {
  use_case_id: string;
  name: string;
  metrics: QualityMetricDefinition[];
  decision_policy: {
    min_weighted_score: number;
    require_all_hard_gates: boolean;
    max_latency_ms_p95: number | null;
  };
  judge_config?: Record<string, unknown>;
  optimization_strategy_map?: Record<string, string[]>;
}): Promise<QualityDirective> {
  return apiRequest<QualityDirective>("/quality/directives", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function listQualityDirectives(useCaseId: string): Promise<QualityDirective[]> {
  return apiRequest<QualityDirective[]>(
    `/quality/directives?use_case_id=${encodeURIComponent(useCaseId)}`,
  );
}

export async function createQualityInputSet(payload: {
  use_case_id: string;
  name: string;
  inputs: QualityInputCase[];
}): Promise<QualityInputSet> {
  return apiRequest<QualityInputSet>("/quality/input-sets", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function listQualityInputSets(useCaseId: string): Promise<QualityInputSet[]> {
  return apiRequest<QualityInputSet[]>(
    `/quality/input-sets?use_case_id=${encodeURIComponent(useCaseId)}`,
  );
}

export async function createQualityRun(payload: {
  prompt_spec_id: string;
  prompt_version_id: string;
  directive_id: string;
  input_set_id: string;
  runtime?: {
    model_provider?: string | null;
    model_name?: string | null;
    params_json?: Record<string, unknown>;
  };
}): Promise<QualityRunSummary> {
  return apiRequest<QualityRunSummary>("/quality/runs", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getQualityRunReport(qualityRunId: string): Promise<QualityRunReport> {
  return apiRequest<QualityRunReport>(`/quality/runs/${qualityRunId}`);
}

export async function submitQualityReviews(
  qualityRunId: string,
  payload: {
    reviews: Array<{
      case_id?: string | null;
      run_id?: string | null;
      decision?: "approve" | "revise" | "reject" | "escalate" | null;
      rating?: number | null;
      correction_text?: string | null;
      failure_tags?: string[];
      notes?: string | null;
    }>;
  },
): Promise<{ saved_count: number; feedback_ids: string[] }> {
  return apiRequest<{ saved_count: number; feedback_ids: string[] }>(
    `/quality/runs/${qualityRunId}/reviews`,
    {
      method: "POST",
      body: JSON.stringify(payload),
    },
  );
}

export async function optimizeQualityRun(
  qualityRunId: string,
  payload: {
    candidate_count?: number;
    feedback_priority?: "high" | "medium" | "low";
    strategy_policy?: {
      use_targeted_strategies?: boolean;
      allow_random_mutation?: boolean;
    };
    runtime_override?: {
      model_provider?: string | null;
      model_name?: string | null;
      params_json?: Record<string, unknown>;
    };
  },
): Promise<QualityOptimizeResponse> {
  return apiRequest<QualityOptimizeResponse>(`/quality/runs/${qualityRunId}/optimize`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function promoteQualityRun(
  qualityRunId: string,
  payload: { prompt_version_id: string; reason?: string | null },
): Promise<{ promoted_prompt_version_id: string; status: string; promoted_at: string }> {
  return apiRequest<{ promoted_prompt_version_id: string; status: string; promoted_at: string }>(
    `/quality/runs/${qualityRunId}/promote`,
    {
      method: "POST",
      body: JSON.stringify(payload),
    },
  );
}
