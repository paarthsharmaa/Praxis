{ pkgs, ... }:

{
  packages = [ pkgs.uv ];

  enterShell = ''
    export UV_PROJECT_ENVIRONMENT="$DEVENV_ROOT/.venv"
    uv sync --locked
  '';

  scripts.format.exec = "uv run ruff format .";
}
