import styles from "./ConfusionMatrix.module.css";

interface ConfusionMatrixProps {
  title: string;
  labels: string[];
  matrix: number[][];
}

/** Rows are actual classes, columns are predicted; the diagonal is tinted. */
export function ConfusionMatrix({ title, labels, matrix }: ConfusionMatrixProps) {
  return (
    <div className={styles.scroll}>
      <table className={styles.table}>
        <caption className="visually-hidden">
          Confusion matrix for {title}. Rows show the actual class, columns show the predicted
          class.
        </caption>
        <thead>
          <tr>
            <th className={styles.corner} scope="col">
              <span className={styles.axis}>
                Actual ↓<br />
                Predicted →
              </span>
            </th>
            {labels.map((label) => (
              <th key={label} scope="col">
                {label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {matrix.map((row, r) => (
            <tr key={labels[r]}>
              <th scope="row">{labels[r]}</th>
              {row.map((cell, c) => (
                <td key={labels[c]} className={r === c ? styles.diagonal : undefined}>
                  {cell}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
