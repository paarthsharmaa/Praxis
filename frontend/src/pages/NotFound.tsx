import { Link } from "react-router";
import { Panel } from "../components/ui/Panel";
import styles from "./NotFound.module.css";

export function NotFound() {
  return (
    <div className={styles.wrap}>
      <title>Not found · Praxis</title>
      <Panel title="Page not found" hint="That project or page does not exist.">
        <Link to="/">Back to projects</Link>
      </Panel>
    </div>
  );
}
