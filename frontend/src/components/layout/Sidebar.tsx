import { Link, NavLink } from "react-router";
import { useProjects } from "../../api/hooks";
import styles from "./Sidebar.module.css";

export function Sidebar() {
  const { data: projects = [] } = useProjects();

  return (
    <aside className={styles.sidebar} aria-label="Sidebar">
      <div className={styles.brand}>
        <Link className={styles.wordmark} to="/">
          Praxis
        </Link>
        <span className={styles.tag}>ML workspace</span>
      </div>

      <nav className={styles.nav} aria-labelledby="sidebar-projects">
        <p className={styles.label} id="sidebar-projects">
          Projects
        </p>
        <ul className={styles.list}>
          {projects.map((p) => (
            <li key={p.id}>
              <NavLink
                to={`/projects/${p.id}`}
                className={({ isActive }) =>
                  isActive ? `${styles.link} ${styles.active}` : styles.link
                }
              >
                <span className={styles.linkTitle}>{p.title}</span>
                <span className={styles.linkTask}>{p.task}</span>
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>

      <div className={styles.foot}>
        <a className={styles.footLink} href="/docs">
          API docs
        </a>
      </div>
    </aside>
  );
}
