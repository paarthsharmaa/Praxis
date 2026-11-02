import { Panel } from "../components/ui/Panel";
import { useCurrentProject } from "./ProjectPage";
import styles from "./DatasetTab.module.css";

export function DatasetTab() {
  const project = useCurrentProject();
  const counts: [string, number][] = [
    ["Raw rows", project.raw_rows],
    ["Clean rows", project.rows],
    ["Train rows", project.train_rows],
    ["Test rows", project.test_rows],
  ];

  return (
    <>
      <Panel title="Row counts">
        <dl className={styles.stats}>
          {counts.map(([label, value]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value.toLocaleString()}</dd>
            </div>
          ))}
        </dl>
      </Panel>

      <Panel
        title="Sample"
        hint={`First ${project.sample_rows.length} usable rows, before training-only missing-value fills.`}
      >
        <div className={styles.scroll} tabIndex={0} role="region" aria-label="Sample rows">
          <table className={styles.table}>
            <thead>
              <tr>
                {project.sample_columns.map((column) => (
                  <th key={column} scope="col">
                    {column}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {project.sample_rows.map((row, r) => (
                <tr key={r}>
                  {row.map((cell, c) => (
                    <td key={c}>{cell || "—"}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
    </>
  );
}
