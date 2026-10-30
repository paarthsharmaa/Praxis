# Praxis

A Python website for three beginner machine-learning projects: Titanic survival,
Iris classification, and IMDb movie-rating prediction.

## Run

```sh
devenv shell
uv run praxis
```

Open **http://127.0.0.1:8000**. If uv is already installed, `uv sync --locked`
followed by `uv run praxis` works without devenv. Dependencies belong to
`pyproject.toml` and `uv.lock`; `devenv.nix` supplies coding tools only. The project
was scaffolded with `uv init --app`, and dependencies were added using `uv add`.

For a different port or host:

```sh
uv run uvicorn praxis.web:app --host 127.0.0.1 --port 8080
```

The datasets ship with the app: startup and training do not download anything.
The first visit to a project trains its models; later visits reuse the in-memory
run. **Retrain model** discards cached runs and trains the selected project again.
Restarting the process also discards all trained models. No database, frontend
build, API key, external font, or JavaScript runtime is needed.

## Explore

- Switch between projects in the sidebar.
- **Overview:** held-out metrics, confusion matrices or actual/predicted ratings,
  classification reports, feature importance, and an interactive prediction form.
- **Dataset:** first ten cleaned rows, raw/usable counts, and split sizes.
- **Methodology:** preprocessing, model choices, and evaluation limitations.
- **Export results:** complete machine-readable JSON, also available at
  `/api/projects/titanic`, `/api/projects/iris`, and `/api/projects/movies`.
- FastAPI's interactive API documentation is at `/docs`.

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
uv build
```

Tests run real training and HTTP requests, including all projects and tabs,
unseen categories, invalid and non-finite inputs, prediction forms, export, and
retraining reproducibility.

## Data

CSV datasets are bundled in `src/praxis/data` and stored as UTF-8.
