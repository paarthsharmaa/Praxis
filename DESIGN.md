# Praxis Dashboard — Design System & UI Brief

## Brief

Praxis is a React machine-learning dashboard for three teaching
projects (Titanic, Iris, Movie ratings). The visual language is **restrained
warm minimalism**: a quiet cream canvas, white
panels, charcoal text, and a single olive accent. Content and data carry the
page; decoration does not.

Non-negotiables:

- No gradients, no emojis, no illustrations, no external assets, no web
  fonts (system stacks only).
- One prominent action per page: **Run prediction**. Retrain and export are
  subtle secondary actions.
- Every metric, label, and table cell comes from the API. Components contain
  no placeholder or hardcoded data values.
- Light and dark color schemes via `prefers-color-scheme`; both are
  first-class.

## Layout

`fixed-sidenav-shell` — the document is the scroll owner at every width;
the sidebar is sticky on desktop. Horizontal overflow is confined to
data/report matrices. No nested vertical scrolling or clipped form controls.

- **Desktop (> 860 px):** a sticky 232 px sidebar owns navigation. Panels sit on a 12-column
  mental grid: metrics strip full width; visualization (center, 2fr) beside
  model details (right, 1fr); prediction form and feature importance below
  in two equal columns.
- **Two-column grids** collapse to one column when the content column (a CSS
  container query, so the sidebar is accounted for) is narrower than 56 rem.
- **Narrow (<= 860 px):** the sidebar becomes a static top nav: wordmark and
  API docs on one row, all three project links below in a three-column grid.
  Below 640 px task labels and the breadcrumb are omitted; the top bar keeps
  only the status pill and actions.
- Main content is fluid (max 80 rem); `--gutter` is 24 px on desktop, 16 px
  on mobile.

## Tokens

All values live as CSS custom properties in `:root`; components never use
literal values.

### Color (light)

| Token | Value | Use |
| --- | --- | --- |
| `--canvas` | `#F6F4EE` | page background, warm cream |
| `--panel` | `#FFFFFF` | cards, tables, sidebar |
| `--panel-sunk` | `#FAF8F3` | inset regions (code-ish blocks, tracks) |
| `--ink` | `#2C2A26` | primary text, warm charcoal |
| `--ink-2` | `#5C594F` | secondary text |
| `--ink-3` | `#6E6A60` | metadata, captions |
| `--line` | `#E5E1D6` | borders, rules |
| `--line-strong` | `#D6D1C2` | emphasized borders |
| `--accent` | `#5C6B34` | olive, primary action & key emphasis |
| `--accent-ink` | `#46521F` | accent text on light tints / hover |
| `--accent-soft` | `#EEF0E2` | selected nav, diagonal cells, tints |
| `--on-accent` | `#FFFFFF` | text on the accent (primary button) |
| `--danger` | `#9E3B2C` | error text |
| `--danger-soft` | `#F8ECE8` | error banner background |
| `--focus` | `#5C6B34` | focus ring (accent) |

### Color (dark, `prefers-color-scheme: dark`)

| Token | Value | Use |
| --- | --- | --- |
| `--canvas` | `#1B1A17` | warm near-black |
| `--panel` | `#232220` | panels |
| `--panel-sunk` | `#1F1E1B` | inset regions |
| `--ink` | `#E9E6DD` | primary text |
| `--ink-2` | `#B4B0A3` | secondary text |
| `--ink-3` | `#B0AA9B` | metadata |
| `--line` | `#3A3833` | borders |
| `--line-strong` | `#4A4740` | emphasized borders |
| `--accent` | `#A7BA74` | lifted olive for contrast on dark |
| `--accent-ink` | `#C4D494` | accent text on dark tints |
| `--accent-soft` | `#2D3222` | selected states |
| `--on-accent` | `#23261B` | text on the accent (primary button) |
| `--danger` | `#D08A7B` | error text |
| `--danger-soft` | `#34231F` | error banner background |
| `--focus` | `#A7BA74` | focus ring |

### Typography

- Sans: `"Helvetica Neue", Helvetica, ui-sans-serif, system-ui, Arial, sans-serif`
  — all prose, labels, headings.
- Mono: `ui-monospace, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace`
  — all metadata and data values: metric numbers, durations, row counts,
  table cells and ids.
- Scale (rem): `--text-xs` 0.8125, `--text-sm` 0.875, `--text-base` 1,
  `--text-md` 1.0625, `--text-lg` 1.75, `--text-xl` 2. Below 640 px,
  xs/sm/base increase to 0.875/0.9375/1.0625.
- Weights: 400 body, 500 emphasis, 600 headings/labels. No italics for data.
- Headings: page title `--text-xl`/600 with tight tracking; panel titles
  `--text-base`/600; section eyebrows `--text-xs`/600 uppercase mono with
  letterspacing.

### Spacing (4 px base)

`--space-1` 4 · `--space-2` 8 · `--space-3` 12 · `--space-4` 16 ·
`--space-5` 20 · `--space-6` 24 · `--space-8` 32 · `--space-10` 40 ·
`--space-12` 48

### Radius, border, elevation

- `--radius-sm` 6 px (inputs, buttons, small chips)
- `--radius-md` 10 px (panels, banners)
- Panels are flat: 1 px `--line` border, no drop shadow. Elevation is
  expressed by fill (`--panel` on `--canvas`), never by blur shadows.
- Focus: `:focus-visible` 2 px solid `--focus` with 2 px offset, on every
  interactive element.

### Motion

Color/background transitions 120 ms ease only; disabled under
`prefers-reduced-motion`.

## Required content

- **Sidebar:** wordmark "Praxis"; project switcher listing all three
  projects with task metadata; footer link to API docs (`/docs`).
- **Top bar:** breadcrumb `Projects / {title} / {tab}`; trained status pill
  ("Trained" / "Training…"); secondary actions — Retrain (subtle button,
  POST `/api/projects/{id}/train`) and Export JSON (text link,
  GET `/api/projects/{id}`).
- **Title block:** generous project title, subtitle, description.
- **Tabs:** Overview / Dataset / Methodology as client-side routes
  (`/projects/{id}`, `/projects/{id}/dataset`, `/projects/{id}/methodology`),
  `aria-current` on the active tab.
- **Overview:** metrics strip (`project.metrics`); central visualization —
  confusion matrix for classification (rows = actual, columns = predicted,
  labels visible, diagonal tinted) or actual-vs-predicted SVG scatter for
  the movie project (`viewBox="0 0 540 280"`, labeled ticks, `<title>` and
  `<desc>`, perfect-prediction reference line); model details panel
  (algorithm, task, features, train/test rows, duration, seed 42, 80/20
  split, per-class report table when present); classifier comparison bars
  when `project.comparisons` is non-empty; prediction form (semantic labels,
  `number` / `select` / `text`+`datalist` per field kind, values preserved
  from `project.fields`) with primary submit "Run prediction"; prediction
  result block (value, detail, probability bars); movie disclaimer about
  vote counts; feature importance bars (`width = value * 100%`).
- **Dataset:** row counts (raw, clean, train, test) and the sample table
  (`sample_columns` x `sample_rows`) in its own horizontal scroll region.
- **Methodology:** training procedure (algorithm, 80/20 held-out split,
  random seed 42, duration — no invented run history or timestamps);
  `project.notes`.
- **Error:** banner with `role="alert"` showing the server-provided text.
- **Accessibility:** skip link to `#main`; semantic landmarks; minimum 44 px
  target size on all interactive elements; visible `:focus-visible`.

## Files

- `frontend/src/styles/tokens.css` — all tokens, light and dark.
- `frontend/src/styles/base.css` — element resets and global helpers.
- `frontend/src/components/**/*.module.css` — one CSS Module per component;
  modules reference tokens only.
- `DESIGN.md` — this document.
