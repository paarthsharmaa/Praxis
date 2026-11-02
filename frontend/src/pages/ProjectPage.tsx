import { Outlet, useLocation, useOutletContext, useParams } from "react-router";
import { isProjectId, useProject, useProjects, useRetrain } from "../api/hooks";
import type { Project, ProjectId } from "../api/types";
import { Topbar } from "../components/layout/Topbar";
import { ProjectHeader } from "../components/project/ProjectHeader";
import { ProjectTabs, TABS } from "../components/project/ProjectTabs";
import { Alert } from "../components/ui/Alert";
import { Skeleton } from "../components/ui/Skeleton";
import { NotFound } from "./NotFound";
import styles from "./ProjectPage.module.css";

export function ProjectPage() {
  const { projectId } = useParams();
  if (!isProjectId(projectId)) return <NotFound />;
  // Keyed so switching projects resets per-project state such as prediction results.
  return <ProjectView key={projectId} projectId={projectId} />;
}

function ProjectView({ projectId }: { projectId: ProjectId }) {
  const project = useProject(projectId);
  const retrain = useRetrain(projectId);
  const summary = useProjects().data?.find((p) => p.id === projectId);
  const { pathname } = useLocation();
  const tab = TABS.find((t) => t.path && pathname.endsWith(`/${t.path}`)) ?? TABS[0];
  const title = project.data?.title ?? summary?.title ?? projectId;
  const busy = project.isFetching || retrain.isPending;

  return (
    <>
      <title>{`${title} · Praxis`}</title>
      <Topbar
        project={{ id: projectId, title }}
        tabLabel={tab.label}
        busy={busy}
        onRetrain={() => retrain.mutate()}
      />
      <div className={styles.page}>
        {retrain.error && <Alert>Retraining failed: {retrain.error.message}</Alert>}
        {project.data ? (
          <>
            <ProjectHeader project={project.data} />
            <ProjectTabs projectId={projectId} />
            <div className={styles.body}>
              <Outlet context={project.data} />
            </div>
          </>
        ) : project.error ? (
          <div className={styles.body}>
            <Alert>Could not load {title}: {project.error.message}</Alert>
          </div>
        ) : (
          <div className={styles.body}>
            <Skeleton label={`Training ${title}… the first visit fits the model.`} />
          </div>
        )}
      </div>
    </>
  );
}

/** The loaded project, for the tab routes rendered inside {@link ProjectPage}. */
export function useCurrentProject() {
  return useOutletContext<Project>();
}
