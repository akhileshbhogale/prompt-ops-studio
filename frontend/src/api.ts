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
