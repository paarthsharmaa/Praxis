"""JSON API for the dashboard, plus the built React app served from the same origin."""

from pathlib import Path
from typing import Annotated, Any, Final, assert_never

from fastapi import Body, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from praxis.schemas import (
    FieldError,
    IrisInput,
    MovieInput,
    Prediction,
    Project,
    ProjectId,
    ProjectSummary,
    TitanicInput,
)
from praxis.training import train

STATIC: Final = Path(__file__).parent / "static"
PROJECTS: Final = [
    ProjectSummary(id="titanic", title="Titanic survival", task="Classification"),
    ProjectSummary(id="iris", title="Iris classification", task="Classification"),
    ProjectSummary(id="movies", title="Movie ratings", task="Regression"),
]

app = FastAPI(
    title="Praxis", description="Reproducible Titanic, Iris, and movie-rating experiments."
)


@app.get("/healthz")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/projects")
def projects() -> list[ProjectSummary]:
    return PROJECTS


@app.get("/api/projects/{project_id}")
def results(project_id: ProjectId) -> Project:
    """Export the actual metrics, chart points, report, and source revision."""
    return train(project_id).project


@app.post("/api/projects/{project_id}/train")
def retrain(project_id: ProjectId) -> Project:
    """Discard cached runs and recompute the requested model from the bundled CSV."""
    train.cache_clear()
    return train(project_id).project


@app.post(
    "/api/projects/{project_id}/predict",
    responses={422: {"model": list[FieldError]}},
)
async def predict(project_id: ProjectId, values: Annotated[dict[str, Any], Body()]) -> Prediction:
    """Validate untrusted values once and report errors per field."""
    try:
        match project_id:
            case "titanic":
                parsed = TitanicInput.model_validate(values).model_dump()
            case "iris":
                parsed = IrisInput.model_validate(values).model_dump()
            case "movies":
                parsed = MovieInput.model_validate(values).model_dump()
            case unreachable:
                assert_never(unreachable)
    except ValidationError as exc:
        errors = [
            FieldError(field=str(error["loc"][0]), message=error["msg"]).model_dump()
            for error in exc.errors()
        ]
        raise HTTPException(status_code=422, detail=errors) from None
    run = await run_in_threadpool(train, project_id)
    return await run_in_threadpool(run.predict, parsed)


# The React app is built into ``static/``. Real files are served directly and every
# other path falls back to ``index.html`` so client-side routes survive a reload.
if (STATIC / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=STATIC / "assets"), name="assets")


@app.get("/{path:path}", include_in_schema=False)
def spa(path: str) -> FileResponse:
    if path.startswith("api/"):
        raise HTTPException(status_code=404)
    file = (STATIC / path).resolve()
    if path and file.is_file() and file.is_relative_to(STATIC.resolve()):
        return FileResponse(file)
    index = STATIC / "index.html"
    if not index.is_file():
        raise HTTPException(
            status_code=503, detail="Frontend not built. Run `uv run praxis` to build it."
        )
    return FileResponse(index)
