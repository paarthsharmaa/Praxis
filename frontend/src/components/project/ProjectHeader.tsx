import type { Project } from "../../api/types";
import styles from "./ProjectHeader.module.css";

export function ProjectHeader({ project }: { project: Project }) {
  return (
    <header className={styles.head}>
      <h1 className={styles.title}>{project.title}</h1>
      <p className={styles.subtitle}>{project.subtitle}</p>
      <p className={styles.lede}>{project.description}</p>
    </header>
  );
}
