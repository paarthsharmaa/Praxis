"""Exercise real datasets, preprocessing, fitted models, and held-out output."""

import numpy as np
import pytest

from praxis.datasets import load_dataset
from praxis.schemas import IrisInput, MovieInput, ProjectId, TitanicInput
from praxis.training import fit_encoder, train


@pytest.mark.parametrize(
    ("project_id", "raw_rows", "clean_rows"),
    [("titanic", 891, 891), ("iris", 150, 150), ("movies", 15509, 7919)],
)
def test_training_uses_bundled_rows_and_complete_holdout(
    project_id: ProjectId,
    raw_rows: int,
    clean_rows: int,
) -> None:
    # Given the bundled CSV.
    dataset = load_dataset(project_id)
    # When the model workflow is trained.
    project = train(project_id).project
    # Then every cleaned row belongs to exactly one split.
    assert dataset.raw_rows == raw_rows
    assert project.rows == clean_rows
    assert project.train_rows + project.test_rows == clean_rows
    assert project.feature_count == len(dataset.columns)
    if project.confusion:
        assert sum(map(sum, project.confusion)) == project.test_rows
        assert sum(row.support for row in project.report) == project.test_rows
    else:
        assert len(project.points) == project.test_rows
        assert all(0 <= p.y <= 10 for p in project.points)


def test_encoder_fills_from_training_rows_and_handles_unknown_categories() -> None:
    # Given training rows that do not contain a held-out age or category.
    dataset = load_dataset("titanic")
    records = [
        ["1", "20", "0", "0", "10", "female", "S"],
        ["2", "40", "0", "0", "20", "male", "S"],
    ]
    encoder = fit_encoder(dataset, records)
    # When a missing age and novel embarkation port cross the boundary.
    transformed = encoder.transform([["3", "", "0", "0", "15", "female", "Z"]])
    # Then the age uses training mean and unknown category is reserved.
    assert transformed[0, 1] == 30
    assert transformed[0, -1] == -1
    assert np.isfinite(transformed).all()


@pytest.mark.parametrize(
    ("project_id", "values"),
    [
        ("titanic", TitanicInput().model_dump()),
        ("iris", IrisInput().model_dump()),
        ("movies", MovieInput().model_dump()),
    ],
)
def test_predictions_use_trained_models(
    project_id: ProjectId, values: dict[str, str | int | float]
) -> None:
    # Given a fitted model.
    run = train(project_id)
    # When a new observation is predicted.
    prediction = run.predict(values)
    # Then probabilities or a rating are genuine model output.
    if run.dataset.labels:
        assert prediction.value in run.dataset.labels
        assert sum(p.value for p in prediction.probabilities) == pytest.approx(1)
        assert all(0 <= p.value <= 1 for p in prediction.probabilities)
    else:
        assert 0 <= float(prediction.value.split()[0]) <= 10


def test_iris_compares_all_four_classifiers() -> None:
    # Given the four Iris estimators.
    # When the workflow is trained.
    project = train("iris").project
    # Then all four models participate in the comparison.
    assert len(project.comparisons) == 4
    assert all(0 <= score.value <= 1 for score in project.comparisons)


def test_training_is_reproducible_after_retrain() -> None:
    # Given one trained Titanic run.
    first = train("titanic").project
    train.cache_clear()
    # When the same bundled data and seed are retrained.
    second = train("titanic").project
    # Then predictions and held-out metrics remain identical.
    assert first.metrics == second.metrics
    assert first.confusion == second.confusion
