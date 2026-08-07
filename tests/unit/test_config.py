from __future__ import annotations

import os

from src.config import get_env


def test_get_env_loads_values_from_project_dotenv(monkeypatch) -> None:
    monkeypatch.delenv("DB_HOST", raising=False)
    monkeypatch.delenv("DB_PORT", raising=False)
    monkeypatch.delenv("DB_NAME", raising=False)
    import src.config as config

    config.load_dotenv(config.PROJECT_ROOT / ".env")
    assert get_env("DB_HOST") == "127.0.0.1"
    assert get_env("DB_PORT") == "3306"
    assert get_env("DB_NAME") == "career_intelligence"


def test_get_env_returns_existing_environment_over_dotenv(monkeypatch) -> None:
    monkeypatch.setenv("DB_HOST", "override-host")
    assert get_env("DB_HOST") == "override-host"
    monkeypatch.delenv("DB_HOST", raising=False)
