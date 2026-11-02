import styles from "./BarList.module.css";

export interface Bar {
  label: string;
  /** Fraction between 0 and 1 that sets the bar length. */
  value: number;
  display: string;
}

export function BarList({ bars, className }: { bars: Bar[]; className?: string }) {
  return (
    <ul className={[styles.bars, className].filter(Boolean).join(" ")}>
      {bars.map((bar) => (
        <li key={bar.label} className={styles.row}>
          <span className={styles.label}>{bar.label}</span>
          <span className={styles.track} aria-hidden="true">
            <span className={styles.fill} style={{ width: `${Math.min(1, bar.value) * 100}%` }} />
          </span>
          <span className={styles.value}>{bar.display}</span>
        </li>
      ))}
    </ul>
  );
}

export const percent = (value: number) => `${(value * 100).toFixed(1)}%`;
