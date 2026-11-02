import styles from "./Skeleton.module.css";

/** Placeholder blocks shown while a model trains on first visit. */
export function Skeleton({ label }: { label: string }) {
  return (
    <div className={styles.wrap} role="status" aria-live="polite">
      <span className="visually-hidden">{label}</span>
      <div className={styles.row}>
        <div className={styles.block} />
        <div className={styles.block} />
        <div className={styles.block} />
      </div>
      <div className={`${styles.block} ${styles.tall}`} />
      <p className={styles.caption} aria-hidden="true">
        {label}
      </p>
    </div>
  );
}
