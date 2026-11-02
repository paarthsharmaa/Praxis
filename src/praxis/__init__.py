"""Praxis: three classic machine-learning projects in one workspace."""

import argparse
import os
import shutil
import signal
import subprocess
import sys
from pathlib import Path

PACKAGE = Path(__file__).parent
FRONTEND = PACKAGE.parents[1] / "frontend"
BUILT_INDEX = PACKAGE / "static" / "index.html"


def _npm(*args: str) -> None:
    npm = shutil.which("npm")
    if npm is None:
        sys.exit("praxis: npm is required to build the frontend (install Node.js 22+).")
    subprocess.run([npm, *args], cwd=FRONTEND, check=True)


def _frontend_is_stale() -> bool:
    """True when the source checkout has changes newer than the last build."""
    if not BUILT_INDEX.is_file():
        return True
    built = BUILT_INDEX.stat().st_mtime
    sources = [FRONTEND / "index.html", FRONTEND / "package.json", FRONTEND / "vite.config.ts"]
    sources += [p for p in (FRONTEND / "src").rglob("*") if p.is_file()]
    return any(p.stat().st_mtime > built for p in sources if p.exists())


def _has_source() -> bool:
    """False for an installed wheel, where the built app ships inside the package."""
    return (FRONTEND / "package.json").is_file()


def _install_frontend() -> None:
    if not (FRONTEND / "node_modules").is_dir():
        _npm("ci" if (FRONTEND / "package-lock.json").is_file() else "install")


def build_frontend(*, force: bool = False) -> None:
    """Install and build the React app when its sources changed."""
    if not _has_source():
        return
    _install_frontend()
    if force or _frontend_is_stale():
        print("praxis: building frontend…", flush=True)
        _npm("run", "build")


def main() -> None:
    """Start the dashboard with ``uv run praxis`` (add ``--dev`` for hot reload)."""
    parser = argparse.ArgumentParser(prog="praxis", description=main.__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument(
        "--dev", action="store_true", help="run the Vite dev server with API auto-reload"
    )
    args = parser.parse_args()

    import uvicorn

    if not args.dev:
        build_frontend()
        print(f"praxis: serving on http://{args.host}:{args.port}", flush=True)
        uvicorn.run("praxis.web:app", host=args.host, port=args.port)
        return

    if not _has_source():
        sys.exit("praxis: --dev needs the source checkout with the frontend/ directory.")
    _install_frontend()
    # Run Vite directly (not through npm) so terminating it really stops the server.
    dev_server = subprocess.Popen(
        [str(FRONTEND / "node_modules" / ".bin" / "vite")],
        cwd=FRONTEND,
        env={**os.environ, "PRAXIS_API": f"http://{args.host}:{args.port}"},
    )
    # Turn SIGTERM into a normal exit so the cleanup below always runs.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    try:
        uvicorn.run(
            "praxis.web:app",
            host=args.host,
            port=args.port,
            reload=True,
            reload_dirs=[str(PACKAGE)],
        )
    finally:
        dev_server.terminate()
        dev_server.wait()
