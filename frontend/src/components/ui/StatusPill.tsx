import styles from "./StatusPill.module.css";

export function StatusPill({ busy }: { busy: boolean }) {
  return (
    <span className={busy ? styles.pill : `${styles.pill} ${styles.ready}`} role="status">
      <span className={styles.dot} aria-hidden="true" />
      {busy ? "Training…" : "Trained"}
    </span>
  );
}
