"""Check the real HTTP interface, including predictions and invalid input."""

import pytest
from fastapi.testclient import TestClient

from praxis.schemas import IrisInput, MovieInput, TitanicInput
from praxis.web import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.mark.parametrize("project_id", ["titanic", "iris", "movies"])
@pytest.mark.parametrize("tab", ["overview", "dataset", "methodology"])
def test_project_views_render(client: TestClient, project_id: str, tab: str) -> None:
    # Given a project and a supported tab.
    # When its real server-rendered page is requested.
    response = client.get(f"/projects/{project_id}", params={"tab": tab})
    # Then the page and stylesheet are served.
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")


@pytest.mark.parametrize(
    ("project_id", "values"),
    [
        ("titanic", TitanicInput().model_dump()),
        ("iris", IrisInput().model_dump()),
        ("movies", MovieInput().model_dump()),
    ],
)
def test_prediction_forms_accept_valid_input(
    client: TestClient,
    project_id: str,
    values: dict[str, str | int | float],
) -> None:
    # Given a valid observation.
    # When its form is submitted.
    response = client.post(f"/projects/{project_id}/predict", data=values)
    # Then a prediction is rendered rather than a validation error.
    assert response.status_code == 200
    assert 'id="prediction-result"' in response.text


@pytest.mark.parametrize("value", ["-1", "nan", "inf", "not-a-number"])
def test_invalid_measurements_return_inline_validation(client: TestClient, value: str) -> None:
    # Given an invalid flower measurement.
    values = IrisInput().model_dump()
    # When that measurement reaches the HTTP boundary.
    response = client.post("/projects/iris/predict", data={**values, "sepal_length": value})
    # Then no prediction is produced and an actionable form error is rendered.
    assert response.status_code == 422
    assert 'role="alert"' in response.text


def test_unknown_project_is_rejected(client: TestClient) -> None:
    # Given a route identifier outside the supported project set.
    # When it is requested.
    response = client.get("/api/projects/unknown")
    # Then validation rejects it without loading a filename from user input.
    assert response.status_code == 422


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
    response = client.post("/projects/iris/train")
    # Then the page succeeds and reproducible metrics are preserved.
    assert response.status_code == 200
    assert client.get("/api/projects/iris").json()["metrics"] == before["metrics"]


def test_home_and_static_assets_are_available(client: TestClient) -> None:
    # Given the website entrypoint.
    # When the home page and its CSS are requested.
    response = client.get("/")
    stylesheet = client.get("/static/style.css")
    # Then the user reaches Titanic with a real stylesheet.
    assert response.status_code == 200
    assert response.url.path == "/projects/titanic"
    assert stylesheet.status_code == 200
