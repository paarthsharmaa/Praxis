import { useId, type ReactNode } from "react";
import styles from "./Panel.module.css";

interface PanelProps {
  title: string;
  hint?: ReactNode;
  as?: "section" | "aside";
  className?: string;
  children: ReactNode;
}

/** The bordered card every dashboard block sits in. */
export function Panel({ title, hint, as: Tag = "section", className, children }: PanelProps) {
  const titleId = useId();
  return (
    <Tag className={[styles.panel, className].filter(Boolean).join(" ")} aria-labelledby={titleId}>
      <header className={styles.head}>
        <h2 className={styles.title} id={titleId}>
          {title}
        </h2>
        {hint && <p className={styles.hint}>{hint}</p>}
      </header>
      {children}
    </Tag>
  );
}

export function PanelSubtitle({ children }: { children: ReactNode }) {
  return <h3 className={styles.subtitle}>{children}</h3>;
}

export function PanelText({ children }: { children: ReactNode }) {
  return <p className={styles.text}>{children}</p>;
}
