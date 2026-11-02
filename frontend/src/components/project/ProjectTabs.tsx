import { NavLink } from "react-router";
import type { ProjectId } from "../../api/types";
import styles from "./ProjectTabs.module.css";

export const TABS = [
  { path: "", label: "Overview" },
  { path: "dataset", label: "Dataset" },
  { path: "methodology", label: "Methodology" },
] as const;

export function ProjectTabs({ projectId }: { projectId: ProjectId }) {
  return (
    <nav className={styles.tabs} aria-label="Project views">
      {TABS.map((tab) => (
        <NavLink
          key={tab.path}
          to={`/projects/${projectId}${tab.path && `/${tab.path}`}`}
          end
          className={({ isActive }) => (isActive ? `${styles.tab} ${styles.active}` : styles.tab)}
        >
          {tab.label}
        </NavLink>
      ))}
    </nav>
  );
}
