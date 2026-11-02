# Praxis

A Python website for three beginner machine-learning projects: Titanic survival,
Iris classification, and IMDb movie-rating prediction.

## Run

```sh
uv run praxis
```

Open **http://127.0.0.1:8000**. The first run installs the frontend packages and
builds the React app (Node.js 22+ and npm are required); later runs rebuild only
when files in `frontend/` changed. `devenv shell` provides uv and Node.js.

```sh
uv run praxis --port 8080          # different port (also --host)
uv run praxis --dev                # Vite on :5173 with hot reload, API on :8000
```

The datasets ship with the app: startup and training do not download anything.
The first visit to a project trains its models; later visits reuse the in-memory
run. **Retrain** discards cached runs and trains the selected project again.
Restarting the process also discards all trained models.

## Layout

| Path | Purpose |
| --- | --- |
| `src/praxis/web.py` | FastAPI JSON API; also serves the built React app |
| `src/praxis/training.py`, `datasets.py`, `schemas.py` | Training workflows and typed models |
| `frontend/` | Vite + React + TypeScript app (React Router, TanStack Query, CSS Modules) |
| `frontend/src/api/` | Typed API client and query hooks (types mirror `schemas.py`) |
| `frontend/src/components/` | `layout/` shell, `ui/` primitives, `charts/`, `project/` panels |
| `frontend/src/pages/` | Project page and its Overview / Dataset / Methodology tabs |
| `frontend/src/styles/tokens.css` | Design tokens from `DESIGN.md`, light and dark |

The build writes to `src/praxis/static/` (git-ignored), so `uv build` ships the
app inside the wheel. Build the frontend first (`uv run praxis` or
`npm run build --prefix frontend`).

### API

| Method | Path | Returns |
| --- | --- | --- |
| GET | `/api/projects` | Project list |
| GET | `/api/projects/{id}` | Full training results (also the "Export JSON" link) |
| POST | `/api/projects/{id}/train` | Retrains and returns fresh results |
| POST | `/api/projects/{id}/predict` | Prediction for a JSON object of field values; 422 lists `{field, message}` errors |

FastAPI's interactive API documentation is at `/docs`.

## Explore

- Switch between projects in the sidebar (a top bar on phones).
- **Overview:** held-out metrics, confusion matrices or actual/predicted ratings,
  classification reports, feature importance, and an interactive prediction form.
- **Dataset:** first ten cleaned rows, raw/usable counts, and split sizes.
- **Methodology:** preprocessing, model choices, and evaluation limitations.
- **Export JSON:** the complete machine-readable results for the project.

## Models and evaluation

All workflows use an 80/20 random split with seed 42. Numeric fills and categorical
vocabularies are fitted **only on training rows** to prevent held-out data leakage.
Unseen categories map to `-1`.

| Project | Data | Models | Output |
| --- | --- | --- | --- |
| Titanic | 891 passengers; 7 features | Random forest classifier | Accuracy, macro F1, confusion matrix, per-class report |
| Iris | 150 flowers; 4 measurements | Logistic regression, KNN (k=3), decision tree, random forest | Four-model comparison, selected-model metrics and probabilities |
| Movies | 15,509 rows; 7,919 with ratings; 8 features | Random forest regressor, 100 trees | MAE, RMSE, R-squared, actual/predicted scatter |

Iris selects the highest test accuracy, breaking ties by classifier order.
Selection and evaluation on one small holdout is optimistic; it is not
cross-validation. Logistic regression permits 1,000 iterations for convergence.
Iris feature importance comes from the separately trained random forest, not
the winning classifier. Forest importance is impurity-based and can favor
high-cardinality features.

Movies retains the first genre, extracts numeric years and durations, removes
vote commas, excludes missing targets, uses median numeric fills and `Unknown`
for missing categorical values. Director and cast use sorted ordinal encodings,
which gives arbitrary numeric distances to categories.
**Votes are post-release information: the movie model is not a pre-release
forecast.** A random split is not a chronological evaluation.

These are educational models, not calibrated probabilities or guarantees.

## Checks

```sh
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run basedpyright
npm run typecheck --prefix frontend
uv build
```

Tests run real training and HTTP requests, including all projects,
unseen categories, invalid and non-finite inputs, prediction forms, export, and
retraining reproducibility.

## Data

CSV datasets are bundled in `src/praxis/data` and stored as UTF-8.
