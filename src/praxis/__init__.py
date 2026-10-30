"""Praxis: three classic machine-learning projects in one workspace."""


def main() -> None:
    """Start the local dashboard with ``uv run praxis``."""
    import uvicorn

    uvicorn.run("praxis.web:app", host="127.0.0.1", port=8000)
