import type { FieldError, Prediction, Project, ProjectId, ProjectSummary } from "./types";

export class ApiError extends Error {
  readonly status: number;
  readonly fieldErrors: FieldError[];

  constructor(status: number, message: string, fieldErrors: FieldError[] = []) {
    super(message);
    this.status = status;
    this.fieldErrors = fieldErrors;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (response.ok) return (await response.json()) as T;

  const body: unknown = await response.json().catch(() => null);
  const detail = body && typeof body === "object" && "detail" in body ? body.detail : null;
  if (Array.isArray(detail) && detail.every((d) => typeof d?.field === "string")) {
    const errors = detail as FieldError[];
    throw new ApiError(response.status, errors.map(formatFieldError).join("; "), errors);
  }
  throw new ApiError(
    response.status,
    typeof detail === "string" ? detail : `Request failed (${response.status})`,
  );
}

export function formatFieldError({ field, message }: FieldError): string {
  const label = field.replaceAll("_", " ");
  return `${label.charAt(0).toUpperCase()}${label.slice(1)}: ${message}`;
}

export const api = {
  projects: () => request<ProjectSummary[]>("/api/projects"),
  project: (id: ProjectId) => request<Project>(`/api/projects/${id}`),
  retrain: (id: ProjectId) => request<Project>(`/api/projects/${id}/train`, { method: "POST" }),
  predict: (id: ProjectId, values: Record<string, string>) =>
    request<Prediction>(`/api/projects/${id}/predict`, {
      method: "POST",
      body: JSON.stringify(values),
    }),
};
