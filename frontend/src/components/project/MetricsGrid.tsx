import type { Metric } from "../../api/types";
import styles from "./MetricsGrid.module.css";

export function MetricsGrid({ metrics }: { metrics: Metric[] }) {
  return (
    <section className={styles.grid} aria-label="Key metrics">
      {metrics.map((m) => (
        <div key={m.label} className={styles.card}>
          <p className={styles.label}>{m.label}</p>
          <p className={styles.value}>{m.value}</p>
          <p className={styles.detail}>{m.detail}</p>
        </div>
      ))}
    </section>
  );
}
