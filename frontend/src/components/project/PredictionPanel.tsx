import { useEffect, useRef, type FormEvent, type Ref } from "react";
import { ApiError } from "../../api/client";
import { usePredict } from "../../api/hooks";
import type { InputField, Prediction, Project } from "../../api/types";
import { Alert } from "../ui/Alert";
import { BarList, percent } from "../ui/BarList";
import { Button } from "../ui/Button";
import { Panel } from "../ui/Panel";
import styles from "./PredictionPanel.module.css";

export function PredictionPanel({ project }: { project: Project }) {
  const predict = usePredict(project.id);
  const resultRef = useRef<HTMLDivElement>(null);
  const error = predict.error;
  const fieldErrors = new Map(
    error instanceof ApiError ? error.fieldErrors.map((e) => [e.field, e.message]) : [],
  );

  // Bring the new result into view, which matters on phones where the form is tall.
  useEffect(() => {
    if (predict.data) resultRef.current?.focus();
  }, [predict.data]);

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const values = project.fields.map((f) => [f.name, String(data.get(f.name) ?? "")]);
    predict.mutate(Object.fromEntries(values));
  }

  return (
    <Panel title="Run a prediction" hint="Evaluate new values against the currently trained model.">
      {error && (
        <div className={styles.alert}>
          <Alert>{error.message}</Alert>
        </div>
      )}
      {predict.data && <Result ref={resultRef} prediction={predict.data} />}

      <form className={styles.form} onSubmit={onSubmit}>
        {project.fields.map((field) => (
          <Field key={field.name} field={field} error={fieldErrors.get(field.name)} />
        ))}
        <div className={styles.actions}>
          <Button variant="primary" type="submit" disabled={predict.isPending}>
            {predict.isPending ? "Predicting…" : "Run prediction"}
          </Button>
          {project.id === "movies" && (
            <p className={styles.note}>
              Estimates reflect vote counts and are not a pre-release forecast.
            </p>
          )}
        </div>
      </form>
    </Panel>
  );
}

function Field({ field, error }: { field: InputField; error?: string }) {
  const id = `field-${field.name}`;
  const errorId = `${id}-error`;
  const common = {
    id,
    name: field.name,
    defaultValue: field.value,
    "aria-invalid": error ? true : undefined,
    "aria-describedby": error ? errorId : undefined,
  };

  return (
    <div className={styles.field}>
      <label htmlFor={id}>{field.label}</label>
      {field.kind === "select" ? (
        <select {...common}>
          {field.options.map((option) => (
            <option key={option} value={option}>
              {option}
            </option>
          ))}
        </select>
      ) : field.kind === "number" ? (
        <input
          {...common}
          type="number"
          inputMode="decimal"
          min={field.min ?? undefined}
          max={field.max ?? undefined}
          step={field.step}
          required
        />
      ) : (
        <>
          <input
            {...common}
            type="text"
            autoComplete="off"
            list={field.options.length ? `${id}-options` : undefined}
            required
          />
          {field.options.length > 0 && (
            <datalist id={`${id}-options`}>
              {field.options.map((option) => (
                <option key={option} value={option} />
              ))}
            </datalist>
          )}
        </>
      )}
      {error && (
        <p className={styles.error} id={errorId}>
          {error}
        </p>
      )}
    </div>
  );
}

function Result({ prediction, ref }: { prediction: Prediction; ref: Ref<HTMLDivElement> }) {
  return (
    <div className={styles.result} ref={ref} role="status" tabIndex={-1}>
      <p className={styles.resultLabel}>Prediction</p>
      <p className={styles.resultValue}>{prediction.value}</p>
      {prediction.detail && <p className={styles.resultDetail}>{prediction.detail}</p>}
      {prediction.probabilities.length > 0 && (
        <BarList
          className={styles.probabilities}
          bars={prediction.probabilities.map((p) => ({ ...p, display: percent(p.value) }))}
        />
      )}
    </div>
  );
}
