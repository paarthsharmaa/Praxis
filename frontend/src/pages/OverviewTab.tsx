import { ConfusionMatrix } from "../components/charts/ConfusionMatrix";
import { ScatterPlot } from "../components/charts/ScatterPlot";
import { MetricsGrid } from "../components/project/MetricsGrid";
import { ModelDetails } from "../components/project/ModelDetails";
import { PredictionPanel } from "../components/project/PredictionPanel";
import { BarList, percent } from "../components/ui/BarList";
import { Panel } from "../components/ui/Panel";
import { useCurrentProject } from "./ProjectPage";
import styles from "./OverviewTab.module.css";

export function OverviewTab() {
  const project = useCurrentProject();

  return (
    <>
      <MetricsGrid metrics={project.metrics} />

      <div className={styles.wideNarrow}>
        <div className={styles.column}>
          {project.confusion.length > 0 ? (
            <Panel
              title="Confusion matrix"
              hint="Rows are actual classes, columns are predicted classes."
            >
              <ConfusionMatrix
                title={project.title}
                labels={project.labels}
                matrix={project.confusion}
              />
            </Panel>
          ) : (
            <Panel
              title="Actual vs predicted"
              hint="Each point is a held-out movie. The diagonal marks a perfect prediction."
            >
              <ScatterPlot points={project.points} />
            </Panel>
          )}

          {project.comparisons.length > 0 && (
            <Panel
              title="Classifier comparison"
              hint="Held-out accuracy of each candidate classifier on this dataset."
            >
              <BarList
                bars={project.comparisons.map((c) => ({ ...c, display: percent(c.value) }))}
              />
            </Panel>
          )}
        </div>

        <ModelDetails project={project} />
      </div>

      <div className={styles.halves}>
        <PredictionPanel project={project} />
        <Panel
          title="Feature importance"
          hint={
            project.id === "iris"
              ? "Impurity-based importance from the comparison random forest, not the selected classifier."
              : "Impurity-based importance in the trained random forest."
          }
        >
          <BarList
            bars={project.importances.map((s) => ({ ...s, display: s.value.toFixed(2) }))}
          />
        </Panel>
      </div>
    </>
  );
}
