import { Outlet } from "react-router";
import { Sidebar } from "./Sidebar";
import styles from "./AppShell.module.css";

/** Fixed sidebar beside a fluid main column; the sidebar becomes a top bar on phones. */
export function AppShell() {
  return (
    <div className={styles.shell}>
      <a className={styles.skip} href="#main">
        Skip to main content
      </a>
      <Sidebar />
      <main className={styles.main} id="main" tabIndex={-1}>
        <Outlet />
      </main>
    </div>
  );
}
