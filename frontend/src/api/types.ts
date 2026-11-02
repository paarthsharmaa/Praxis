// Mirrors the Pydantic models in src/praxis/schemas.py.

export type ProjectId = "titanic" | "iris" | "movies";
export type Task = "Classification" | "Regression";

export interface ProjectSummary {
  id: ProjectId;
  title: string;
  task: Task;
}

export interface Metric {
  label: string;
  value: string;
  detail: string;
}

export interface Score {
  label: string;
  value: number;
}

export interface Point {
  x: number;
  y: number;
}

export interface ReportRow {
  label: string;
  precision: string;
  recall: string;
  f1: string;
  support: number;
}

export interface InputField {
  name: string;
  label: string;
  kind: "number" | "select" | "text";
  value: string;
  min: number | null;
  max: number | null;
  step: string;
  options: string[];
}

export interface Project {
  id: ProjectId;
  title: string;
  subtitle: string;
  description: string;
  task: Task;
  algorithm: string;
  rows: number;
  raw_rows: number;
  train_rows: number;
  test_rows: number;
  feature_count: number;
  duration: string;
  metrics: Metric[];
  comparisons: Score[];
  labels: string[];
  confusion: number[][];
  points: Point[];
  importances: Score[];
  sample_columns: string[];
  sample_rows: string[][];
  fields: InputField[];
  notes: string[];
  report: ReportRow[];
}

export interface Prediction {
  value: string;
  detail: string;
  probabilities: Score[];
}

export interface FieldError {
  field: string;
  message: string;
}
