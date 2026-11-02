import { DetailsList } from "../components/ui/DetailsList";
import { Panel, PanelText } from "../components/ui/Panel";
import { useCurrentProject } from "./ProjectPage";
import styles from "./MethodologyTab.module.css";

export function MethodologyTab() {
  const project = useCurrentProject();

  return (
    <>
      <Panel title="Training procedure">
        <DetailsList
          wide
          rows={[
            ["Algorithm", project.algorithm],
            ["Task", project.task],
            ["Features", project.feature_count],
            ["Split", "80% train / 20% held-out test"],
            ["Random seed", 42],
            ["Trained in", project.duration],
          ]}
        />
        <PanelText>
          The cleaned dataset is split once into an 80% training set and a 20% held-out test set
          using random seed 42. The model is fit on the training rows and evaluated once on the
          held-out rows; the metrics on the overview tab describe that held-out evaluation.
        </PanelText>
      </Panel>

      <Panel title="Notes">
        <ul className={styles.notes}>
          {project.notes.map((note) => (
            <li key={note}>{note}</li>
          ))}
        </ul>
      </Panel>
    </>
  );
}
