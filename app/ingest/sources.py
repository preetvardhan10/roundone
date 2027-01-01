"""Per-source configuration that drives ingestion.

Each source is one JSON file: which company it belongs to, where to fetch, how
often to poll, and which parser handles it. Loading is strict, because a typo in
a source file should fail loudly at startup rather than quietly produce nothing.
"""

from __future__ import annotations

import json
import re
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, Field, HttpUrl, ValidationError, field_validator

SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{1,48}$")


class SourceKind(StrEnum):
    """What kind of page a source points at."""

    CAREER_PAGE = "career_page"
    CIRCULAR = "circular"


class SourceConfig(BaseModel):
    """One configured place to look for openings."""

    id: str
    company: str
    kind: SourceKind
    url: HttpUrl
    poll_minutes: int = Field(default=360, ge=5, le=10_080)
    parser: str = "generic"

    @field_validator("id")
    @classmethod
    def _valid_slug(cls, value: str) -> str:
        if not SLUG.match(value):
            raise ValueError("must be lowercase letters, digits or dashes, 2-49 characters")
        return value

    @field_validator("company", "parser")
    @classmethod
    def _not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value


class SourceConfigError(Exception):
    """A source file is missing, malformed or contradicts another source."""


def load_source(path: Path) -> SourceConfig:
    """Read one source file, raising ``SourceConfigError`` with the file named."""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SourceConfigError(f"{path.name}: not valid JSON ({exc.msg})") from exc
    except OSError as exc:
        raise SourceConfigError(f"{path.name}: {exc.strerror}") from exc

    if not isinstance(raw, dict):
        raise SourceConfigError(f"{path.name}: expected a JSON object")

    try:
        return SourceConfig(**raw)
    except ValidationError as exc:
        raise SourceConfigError(f"{path.name}: {_summarise(exc)}") from exc


def load_sources(directory: Path) -> dict[str, SourceConfig]:
    """Load every ``*.json`` source file in a directory, keyed by source id."""
    directory = Path(directory)
    if not directory.is_dir():
        raise SourceConfigError(f"{directory}: source directory does not exist")

    sources: dict[str, SourceConfig] = {}
    for path in sorted(directory.glob("*.json")):
        source = load_source(path)
        if source.id in sources:
            raise SourceConfigError(f"{path.name}: duplicate source id '{source.id}'")
        sources[source.id] = source
    return sources


def _summarise(error: ValidationError) -> str:
    return "; ".join(
        f"{'.'.join(str(part) for part in problem['loc']) or 'config'}: {problem['msg']}"
        for problem in error.errors()
    )
