"""Check the real HTTP interface, including predictions and invalid input."""

import pytest
from fastapi.testclient import TestClient

from praxis.schemas import IrisInput, MovieInput, TitanicInput
from praxis.web import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def test_project_list_names_every_project(client: TestClient) -> None:
    response = client.get("/api/projects")
    assert response.status_code == 200
    assert [p["id"] for p in response.json()] == ["titanic", "iris", "movies"]


@pytest.mark.parametrize("project_id", ["titanic", "iris", "movies"])
def test_project_results_are_served(client: TestClient, project_id: str) -> None:
    # Given a supported project.
    # When its training results are requested.
    response = client.get(f"/api/projects/{project_id}")
    # Then the full project, including form fields, is returned.
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == project_id
    assert body["metrics"] and body["fields"]


@pytest.mark.parametrize(
    ("project_id", "values"),
    [
        ("titanic", TitanicInput().model_dump()),
        ("iris", IrisInput().model_dump()),
        ("movies", MovieInput().model_dump()),
    ],
)
def test_predictions_accept_valid_input(
    client: TestClient,
    project_id: str,
    values: dict[str, str | int | float],
) -> None:
    # Given a valid observation, sent as strings the way the form sends it.
    payload = {key: str(value) for key, value in values.items()}
    # When it is submitted.
    response = client.post(f"/api/projects/{project_id}/predict", json=payload)
    # Then a prediction is returned rather than a validation error.
    assert response.status_code == 200
    assert response.json()["value"]


@pytest.mark.parametrize("value", ["-1", "nan", "inf", "not-a-number"])
def test_invalid_measurements_return_field_errors(client: TestClient, value: str) -> None:
    # Given an invalid flower measurement.
    values = {**IrisInput().model_dump(), "sepal_length": value}
    # When that measurement reaches the HTTP boundary.
    response = client.post("/api/projects/iris/predict", json=values)
    # Then no prediction is produced and the error names the field.
    assert response.status_code == 422
    assert [e["field"] for e in response.json()["detail"]] == ["sepal_length"]


def test_unknown_project_is_rejected(client: TestClient) -> None:
    # Given a route identifier outside the supported project set.
    # When it is requested.
    response = client.get("/api/projects/unknown")
    # Then validation rejects it without loading a filename from user input.
    assert response.status_code == 422


def test_unknown_api_route_is_not_the_app(client: TestClient) -> None:
    assert client.get("/api/nothing/here").status_code == 404


def test_export_contains_real_training_output(client: TestClient) -> None:
    # Given a trained experiment.
    # When its machine-readable report is exported.
    response = client.get("/api/projects/titanic")
    # Then the export has the complete held-out observations.
    assert response.status_code == 200
    result = response.json()
    assert result["train_rows"] == 712
    assert result["test_rows"] == 179
    assert sum(map(sum, result["confusion"])) == result["test_rows"]


def test_retrain_runs_the_model_again(client: TestClient) -> None:
    # Given an existing cached run.
    before = client.get("/api/projects/iris").json()
    # When the user requests fresh training.
    response = client.post("/api/projects/iris/train")
    # Then it succeeds and reproducible metrics are preserved.
    assert response.status_code == 200
    assert response.json()["metrics"] == before["metrics"]


def test_client_routes_fall_back_to_the_app(client: TestClient) -> None:
    # Given the built React app (skipped when the frontend has not been built).
    index = client.get("/")
    if index.status_code == 503:
        pytest.skip("frontend not built")
    # When a client-side route is loaded directly.
    response = client.get("/projects/movies/dataset")
    # Then the same single-page app is served for the router to handle.
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert response.text == index.text
