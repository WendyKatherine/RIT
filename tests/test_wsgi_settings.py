"""El entrypoint WSGI exige DJANGO_SETTINGS_MODULE (D-02)."""

import os
import subprocess
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def _clean_env() -> dict[str, str]:
    env = os.environ.copy()
    for key in list(env):
        if key.startswith("DJANGO_"):
            del env[key]
    env["PYTHONPATH"] = PROJECT_ROOT
    return env


def test_wsgi_requires_settings_module() -> None:
    """Sin la variable, el import falla con un mensaje que dice que hacer."""
    result = subprocess.run(
        [sys.executable, "-c", "import config.wsgi"],
        cwd=PROJECT_ROOT,
        env=_clean_env(),
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert "DJANGO_SETTINGS_MODULE" in result.stderr


def test_wsgi_starts_with_settings_module() -> None:
    """Con la variable definida importa sin conectarse a la base."""
    env = _clean_env()
    env["DJANGO_SETTINGS_MODULE"] = "config.settings.dev"
    env["DJANGO_ALLOWED_HOSTS"] = "localhost"
    env["DATABASE_URL"] = "postgres://rit:***@localhost:5433/rit_website"

    result = subprocess.run(
        [sys.executable, "-c", "import config.wsgi; print('OK')"],
        cwd=PROJECT_ROOT,
        env=env,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert "OK" in result.stdout
