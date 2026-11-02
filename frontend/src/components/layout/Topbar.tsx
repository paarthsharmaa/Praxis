import { Link } from "react-router";
import type { Project } from "../../api/types";
import { Button, ButtonLink } from "../ui/Button";
import { StatusPill } from "../ui/StatusPill";
import styles from "./Topbar.module.css";

interface TopbarProps {
  project: Pick<Project, "id" | "title">;
  tabLabel: string;
  busy: boolean;
  onRetrain: () => void;
}

export function Topbar({ project, tabLabel, busy, onRetrain }: TopbarProps) {
  return (
    <div className={styles.topbar}>
      <nav className={styles.crumbs} aria-label="Breadcrumb">
        <ol>
          <li>
            <Link to="/">Projects</Link>
          </li>
          <li aria-hidden="true">/</li>
          <li>
            <Link to={`/projects/${project.id}`}>{project.title}</Link>
          </li>
          <li aria-hidden="true">/</li>
          <li aria-current="page">{tabLabel}</li>
        </ol>
      </nav>

      <div className={styles.actions}>
        <StatusPill busy={busy} />
        <Button onClick={onRetrain} disabled={busy}>
          Retrain
        </Button>
        <ButtonLink href={`/api/projects/${project.id}`} target="_blank" rel="noreferrer">
          Export JSON
        </ButtonLink>
      </div>
    </div>
  );
}
