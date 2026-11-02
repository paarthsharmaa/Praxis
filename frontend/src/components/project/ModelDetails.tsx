import type { Project } from "../../api/types";
import { DetailsList } from "../ui/DetailsList";
import { Panel, PanelSubtitle } from "../ui/Panel";
import styles from "./ModelDetails.module.css";

export function ModelDetails({ project }: { project: Project }) {
  return (
    <Panel title="Model details" as="aside">
      <DetailsList
        rows={[
          ["Algorithm", project.algorithm],
          ["Task", project.task],
          ["Features", project.feature_count],
          ["Train rows", project.train_rows.toLocaleString()],
          ["Test rows", project.test_rows.toLocaleString()],
          ["Split", "80 / 20 held-out"],
          ["Random seed", 42],
          ["Trained in", project.duration],
        ]}
      />
      {project.report.length > 0 && (
        <>
          <PanelSubtitle>Per-class report</PanelSubtitle>
          <div className={styles.scroll}>
            <table className={styles.table}>
              <thead>
                <tr>
                  <th scope="col">Class</th>
                  <th scope="col">Prec.</th>
                  <th scope="col">Rec.</th>
                  <th scope="col">F1</th>
                  <th scope="col">Support</th>
                </tr>
              </thead>
              <tbody>
                {project.report.map((r) => (
                  <tr key={r.label}>
                    <th scope="row">{r.label}</th>
                    <td>{r.precision}</td>
                    <td>{r.recall}</td>
                    <td>{r.f1}</td>
                    <td>{r.support}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </Panel>
  );
}
