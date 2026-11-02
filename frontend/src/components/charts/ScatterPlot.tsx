import { useId } from "react";
import type { Point } from "../../api/types";
import styles from "./ScatterPlot.module.css";

const W = 540;
const H = 280;
const LEFT = 45;
const RIGHT = 505;
const TOP = 30;
const BOTTOM = 240;
const TICKS = [0, 2, 4, 6, 8, 10];

const x = (v: number) => LEFT + (v / 10) * (RIGHT - LEFT);
const y = (v: number) => BOTTOM - (v / 10) * (BOTTOM - TOP);

/** Actual vs predicted ratings on a 0–10 scale with a perfect-prediction diagonal. */
export function ScatterPlot({ points }: { points: Point[] }) {
  const id = useId();
  return (
    <svg
      className={styles.plot}
      viewBox={`0 0 ${W} ${H}`}
      role="img"
      aria-labelledby={`${id}-title ${id}-desc`}
    >
      <title id={`${id}-title`}>Actual versus predicted ratings</title>
      <desc id={`${id}-desc`}>
        Scatter plot of {points.length} held-out movies. The horizontal axis is the actual rating
        from 0 to 10; the vertical axis is the predicted rating from 0 to 10. Points on the dashed
        diagonal were predicted exactly.
      </desc>
      {TICKS.map((t) => (
        <g key={t}>
          <line className={styles.grid} x1={x(t)} y1={BOTTOM} x2={x(t)} y2={TOP} />
          <line className={styles.grid} x1={LEFT} y1={y(t)} x2={RIGHT} y2={y(t)} />
          <text className={styles.tick} x={x(t)} y={BOTTOM + 16} textAnchor="middle">
            {t}
          </text>
          <text className={styles.tick} x={LEFT - 9} y={y(t) + 3} textAnchor="end">
            {t}
          </text>
        </g>
      ))}
      <line className={styles.axis} x1={LEFT} y1={BOTTOM} x2={RIGHT} y2={BOTTOM} />
      <line className={styles.axis} x1={LEFT} y1={BOTTOM} x2={LEFT} y2={TOP} />
      <line className={styles.reference} x1={x(0)} y1={y(0)} x2={x(10)} y2={y(10)} />
      {points.map((p, i) => (
        <circle key={i} className={styles.dot} cx={x(p.x)} cy={y(p.y)} r={3} />
      ))}
      <text className={styles.label} x={(LEFT + RIGHT) / 2} y={H - 7} textAnchor="middle">
        Actual rating
      </text>
      <text
        className={styles.label}
        x={12}
        y={(TOP + BOTTOM) / 2}
        textAnchor="middle"
        transform={`rotate(-90 12 ${(TOP + BOTTOM) / 2})`}
      >
        Predicted rating
      </text>
    </svg>
  );
}
