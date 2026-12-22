"""Loads config.yaml, exclude.yaml and API keys from the environment."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def _load_yaml(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


@dataclass
class Settings:
    root: Path
    config: dict
    exclude: dict
    anthropic_key: str | None = None
    youtube_key: str | None = None
    tavily_key: str | None = None
    data_dir: Path = field(init=False)
    docs_dir: Path = field(init=False)

    def __post_init__(self) -> None:
        self.data_dir = self.root / "data"
        self.docs_dir = self.root / "docs"

    @property
    def db_path(self) -> Path:
        return self.data_dir / "radar.db"

    def source(self, name: str) -> dict:
        return self.config.get("sources", {}).get(name, {}) or {}


def load(root: Path | None = None, out_dir: Path | None = None) -> Settings:
    """Read settings. `out_dir` redirects data/ and docs/ (used by demo mode and tests)."""
    root = root or ROOT
    try:
        from dotenv import load_dotenv

        load_dotenv(root / ".env")
    except ImportError:
        pass
    s = Settings(
        root=root,
        config=_load_yaml(root / "config.yaml"),
        exclude=_load_yaml(root / "exclude.yaml"),
        anthropic_key=os.environ.get("ANTHROPIC_API_KEY") or None,
        youtube_key=os.environ.get("YOUTUBE_API_KEY") or None,
        tavily_key=os.environ.get("TAVILY_API_KEY") or None,
    )
    if out_dir is not None:
        s.data_dir = out_dir / "data"
        s.docs_dir = out_dir / "docs"
    s.data_dir.mkdir(parents=True, exist_ok=True)
    s.docs_dir.mkdir(parents=True, exist_ok=True)
    return s
