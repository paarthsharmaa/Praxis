import type { ReactNode } from "react";
import styles from "./DetailsList.module.css";

export function DetailsList({ rows, wide }: { rows: [string, ReactNode][]; wide?: boolean }) {
  return (
    <dl className={wide ? `${styles.list} ${styles.wide}` : styles.list}>
      {rows.map(([label, value]) => (
        <div key={label} className={styles.row}>
          <dt>{label}</dt>
          <dd>{value}</dd>
        </div>
      ))}
    </dl>
  );
}
