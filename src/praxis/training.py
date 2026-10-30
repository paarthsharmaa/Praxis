"""Reproducible training workflows for three machine-learning experiments."""

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from time import perf_counter
from typing import Final, assert_never

import numpy as np
from numpy.typing import NDArray
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    mean_absolute_error,
    r2_score,
    root_mean_squared_error,
)
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

from praxis.datasets import Dataset, load_dataset
from praxis.schemas import Metric, Point, Prediction, Project, ProjectId, ReportRow, Score

SEED: Final = 42
type Estimator = (
    RandomForestClassifier
    | RandomForestRegressor
    | LogisticRegression
    | KNeighborsClassifier
    | DecisionTreeClassifier
)


@dataclass(frozen=True, slots=True)
class Encoder:
    """Numeric fills and categorical vocabularies learned exclusively on training rows."""

    fills: tuple[float, ...]
    categories: tuple[dict[str, int], ...]
    modes: tuple[str, ...]

    def transform(self, records: list[list[str]]) -> NDArray[np.float64]:
        """Keep novel categories distinct with the reserved value -1."""
        count = len(self.fills)
        return np.array(
            [
                [float(row[i]) if row[i] else fill for i, fill in enumerate(self.fills)]
                + [
                    mapping.get(row[count + i] or self.modes[i], -1)
                    for i, mapping in enumerate(self.categories)
                ]
                for row in records
            ],
            dtype=np.float64,
        )


@dataclass(frozen=True, slots=True)
class TrainingRun:
    dataset: Dataset
    encoder: Encoder
    model: Estimator
    project: Project

    def predict(self, values: dict[str, str | int | float]) -> Prediction:
        """Use the same feature order and preprocessing used for held-out evaluation."""
        row = [str(values[name]) for name in self.dataset.names]
        features = self.encoder.transform([row])
        value = float(self.model.predict(features)[0])
        match self.model:
            case RandomForestRegressor():
                unknown = sum(
                    row[len(self.encoder.fills) + i] not in mapping
                    for i, mapping in enumerate(self.encoder.categories)
                )
                return Prediction(
                    value=f"{value:.2f} / 10",
                    detail=f"Estimated IMDb rating. Includes audience votes, so this is not a pre-release forecast. {unknown} unseen categorical values encoded as -1.",
                )
            case (
                RandomForestClassifier()
                | LogisticRegression()
                | KNeighborsClassifier()
                | DecisionTreeClassifier()
            ):
                probabilities = self.model.predict_proba(features)[0]
            case unreachable:
                assert_never(unreachable)
        return Prediction(
            value=self.dataset.labels[int(value)],
            detail="Model probabilities are estimates, not guarantees.",
            probabilities=[
                Score(label=label, value=float(p))
                for label, p in zip(self.dataset.labels, probabilities, strict=True)
            ],
        )


def fit_encoder(dataset: Dataset, records: list[list[str]]) -> Encoder:
    """Fit preprocessing on training rows to prevent held-out data leakage."""
    fills: list[float] = []
    categories: list[dict[str, int]] = []
    modes: list[str] = []
    for i in range(dataset.numeric_count):
        present = [float(r[i]) for r in records if r[i]]
        aggregate = np.mean(present) if dataset.id == "titanic" else np.median(present)
        fills.append(float(aggregate))
    for i in range(dataset.numeric_count, len(dataset.columns)):
        present = [r[i] for r in records if r[i]]
        mode = (
            max(sorted(set(present)), key=present.count) if dataset.id == "titanic" else "Unknown"
        )
        vocabulary = sorted({r[i] or mode for r in records})
        categories.append({v: index for index, v in enumerate(vocabulary)})
        modes.append(mode)
    return Encoder(tuple(fills), tuple(categories), tuple(modes))


@lru_cache(maxsize=3)
def train(project_id: ProjectId) -> TrainingRun:
    """Train once per process; no fabricated metrics or serialized untrusted models."""
    start = perf_counter()
    dataset = load_dataset(project_id)
    train_indices, test_indices = train_test_split(
        np.arange(len(dataset.records)), test_size=0.2, random_state=SEED
    )
    train_records = [dataset.records[int(i)] for i in train_indices]
    test_records = [dataset.records[int(i)] for i in test_indices]
    encoder = fit_encoder(dataset, train_records)
    x_train, x_test = encoder.transform(train_records), encoder.transform(test_records)
    y_train, y_test = dataset.target[train_indices], dataset.target[test_indices]
    candidates: list[tuple[str, Estimator]]
    forest: RandomForestClassifier | RandomForestRegressor
    match project_id:
        case "iris":
            forest = RandomForestClassifier(random_state=SEED)
            candidates = [
                ("Logistic regression", LogisticRegression(max_iter=1000, random_state=SEED)),
                ("K-nearest neighbors", KNeighborsClassifier(n_neighbors=3)),
                ("Decision tree", DecisionTreeClassifier(random_state=SEED)),
                ("Random forest", forest),
            ]
        case "movies":
            forest = RandomForestRegressor(n_estimators=100, random_state=SEED, n_jobs=1)
            candidates = [("Random forest regressor", forest)]
        case "titanic":
            forest = RandomForestClassifier(random_state=SEED)
            candidates = [("Random forest classifier", forest)]
        case unreachable:
            assert_never(unreachable)
    scores: list[Score] = []
    best_score = -np.inf
    best_name, best = candidates[0]
    for name, estimator in candidates:
        estimator.fit(x_train, y_train)
        score = float(estimator.score(x_test, y_test))
        scores.append(Score(label=name, value=score))
        if score > best_score:
            best_score, best_name, best = score, name, estimator
    predicted = best.predict(x_test)
    report: list[ReportRow] = []
    confusion: list[list[int]] = []
    points: list[Point] = []
    if dataset.labels:
        label_ids = list(range(len(dataset.labels)))
        matrix = confusion_matrix(y_test, predicted, labels=label_ids)
        hits = matrix.diagonal().astype(np.float64)
        support = matrix.sum(axis=1)
        predicted_counts = matrix.sum(axis=0)
        precision = np.divide(
            hits, predicted_counts, out=np.zeros_like(hits), where=predicted_counts != 0
        )
        recall = np.divide(hits, support, out=np.zeros_like(hits), where=support != 0)
        f1 = np.divide(
            2 * precision * recall,
            precision + recall,
            out=np.zeros_like(hits),
            where=(precision + recall) != 0,
        )
        report = [
            ReportRow(
                label=label,
                precision=f"{precision[i]:.3f}",
                recall=f"{recall[i]:.3f}",
                f1=f"{f1[i]:.3f}",
                support=int(support[i]),
            )
            for i, label in enumerate(dataset.labels)
        ]
        confusion = matrix.tolist()
        metrics = [
            Metric(
                label="Test accuracy",
                value=f"{accuracy_score(y_test, predicted):.1%}",
                detail="Correct predictions on held-out rows",
            ),
            Metric(
                label="Macro F1", value=f"{np.mean(f1):.3f}", detail="Equal weight for every class"
            ),
            Metric(
                label="Test samples",
                value=f"{len(y_test):,}",
                detail=f"From {len(dataset.records):,} total records",
            ),
        ]
    else:
        metrics = [
            Metric(
                label="Mean absolute error",
                value=f"{mean_absolute_error(y_test, predicted):.3f}",
                detail="Average error in rating points; lower is better",
            ),
            Metric(
                label="Root mean squared error",
                value=f"{root_mean_squared_error(y_test, predicted):.3f}",
                detail="Penalizes larger prediction errors",
            ),
            Metric(
                label="R-squared",
                value=f"{r2_score(y_test, predicted):.3f}",
                detail="Held-out variance explained; higher is better",
            ),
        ]
        points = [Point(x=float(a), y=float(p)) for a, p in zip(y_test, predicted, strict=True)]
    # Iris also trains a comparison forest; use its impurity importances
    # rather than misrepresenting logistic coefficients as comparable magnitudes.
    importances = [
        Score(label=column.replace("_", " ").capitalize(), value=float(value))
        for column, value in zip(dataset.columns, forest.feature_importances_, strict=True)
    ]
    fields = [
        field.model_copy(
            update={
                "options": [
                    value
                    for value, _ in Counter(
                        row[i] or encoder.modes[i - dataset.numeric_count] for row in train_records
                    ).most_common(50)
                ],
            }
        )
        if i >= dataset.numeric_count and field.kind == "text"
        else field
        for i, field in enumerate(dataset.fields)
    ]
    notes = [
        "Datasets are bundled with the application; training does not require network access.",
        "80/20 train/test split with random seed 42. No stratification.",
        "Numeric fill values and sorted categorical encodings are fitted only on training rows. Unseen categories use -1.",
        "The held-out set is not used for fitting. Results are educational estimates from a single split.",
    ]
    if project_id == "iris":
        notes += [
            "Four classifiers are compared. Ties select the first model. Logistic regression allows 1,000 iterations for convergence.",
            "Selection and evaluation use the same small test set, so the best score is optimistic. Feature importance is from the separately trained random forest, not the selected classifier.",
        ]
    if project_id == "movies":
        notes += [
            f"Removed {dataset.raw_rows - len(dataset.records):,} rows without a rating. Extract year, remove duration units and vote commas, and retain the first genre.",
            "Uses year, duration, votes, genre, director, and three actors. Votes are post-release information, so this is not a pre-release forecast.",
            "A random split can include related films on both sides; this is not a chronological evaluation.",
        ]
    project = Project(
        id=project_id,
        title=dataset.title,
        subtitle=dataset.subtitle,
        description=dataset.description,
        task="Classification" if dataset.labels else "Regression",
        algorithm=best_name,
        rows=len(dataset.records),
        raw_rows=dataset.raw_rows,
        train_rows=len(y_train),
        test_rows=len(y_test),
        feature_count=len(dataset.columns),
        duration=f"{perf_counter() - start:.2f} s",
        metrics=metrics,
        comparisons=scores if project_id == "iris" else [],
        labels=dataset.labels,
        confusion=confusion,
        points=points,
        importances=sorted(importances, key=lambda s: s.value, reverse=True),
        sample_columns=[
            *dataset.columns,
            "Rating" if not dataset.labels else "Species" if project_id == "iris" else "Survived",
        ],
        sample_rows=[
            [
                *row,
                str(float(dataset.target[i]))
                if not dataset.labels
                else dataset.labels[int(dataset.target[i])],
            ]
            for i, row in enumerate(dataset.records[:10])
        ],
        fields=fields,
        notes=notes,
        report=report,
    )
    return TrainingRun(dataset, encoder, best, project)
