"""Small server-rendered website; model training runs in synchronous worker threads."""

from pathlib import Path
from typing import Final, assert_never

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from praxis.schemas import (
    IrisInput,
    MovieInput,
    Prediction,
    Project,
    ProjectId,
    Tab,
    TitanicInput,
)
from praxis.training import train

PACKAGE: Final = Path(__file__).parent
PROJECTS: Final = [
    {"id": "titanic", "title": "Titanic survival", "task": "Classification"},
    {"id": "iris", "title": "Iris classification", "task": "Classification"},
    {"id": "movies", "title": "Movie ratings", "task": "Regression"},
]
app = FastAPI(
    title="Praxis", description="Reproducible Titanic, Iris, and movie-rating experiments."
)
app.mount("/static", StaticFiles(directory=PACKAGE / "static"), name="static")
templates: Final = Jinja2Templates(directory=PACKAGE / "templates")


def render(
    request: Request,
    project: Project,
    tab: Tab = "overview",
    prediction: Prediction | None = None,
    error: str | None = None,
    *,
    trained: bool = True,
    status_code: int = 200,
) -> HTMLResponse:
    """Keep the complete training result available on every view."""
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "project": project,
            "projects": PROJECTS,
            "tab": tab,
            "prediction": prediction,
            "error": error,
            "trained": trained,
        },
        status_code=status_code,
    )


@app.get("/", include_in_schema=False)
def home() -> RedirectResponse:
    return RedirectResponse("/projects/titanic", status_code=303)


@app.get("/healthz")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/projects/{project_id}", response_class=HTMLResponse)
def dashboard(request: Request, project_id: ProjectId, tab: Tab = "overview") -> HTMLResponse:
    return render(request, train(project_id).project, tab)


@app.get("/api/projects/{project_id}", response_model=Project)
def results(project_id: ProjectId) -> Project:
    """Export the actual metrics, chart points, report, and source revision."""
    return train(project_id).project


@app.post("/projects/{project_id}/train", response_class=HTMLResponse)
def retrain(request: Request, project_id: ProjectId) -> HTMLResponse:
    """Discard cached runs and recompute the requested model from the bundled CSV."""
    train.cache_clear()
    return render(request, train(project_id).project, trained=True)


@app.post("/projects/{project_id}/predict", response_class=HTMLResponse)
async def predict(request: Request, project_id: ProjectId) -> HTMLResponse:
    """Parse untrusted form values once, with errors shown beside the form."""
    form = await request.form()
    run = await run_in_threadpool(train, project_id)
    project = run.project.model_copy(
        update={
            "fields": [
                field.model_copy(update={"value": str(form.get(field.name, field.value))})
                for field in run.project.fields
            ],
        }
    )
    try:
        match project_id:
            case "titanic":
                values = TitanicInput.model_validate(form).model_dump()
            case "iris":
                values = IrisInput.model_validate(form).model_dump()
            case "movies":
                values = MovieInput.model_validate(form).model_dump()
            case unreachable:
                assert_never(unreachable)
    except ValidationError as exc:
        messages = [
            f"{str(error['loc'][0]).replace('_', ' ').capitalize()}: {error['msg']}"
            for error in exc.errors()
        ]
        return render(request, project, error="; ".join(messages), status_code=422)
    prediction = await run_in_threadpool(run.predict, values)
    return render(request, project, prediction=prediction)
