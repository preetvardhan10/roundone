"""The posting RoundOne keeps: one opening, as read from one source."""

from __future__ import annotations

import hashlib
import re
from datetime import date

from pydantic import BaseModel, field_validator

WHITESPACE = re.compile(r"\s+")


def normalise(text: str) -> str:
    """Collapse runs of whitespace and trim, so scraped text compares cleanly."""
    return WHITESPACE.sub(" ", text).strip()


def fingerprint(*parts: str | None) -> str:
    """A stable key for the same opening seen again, case and spacing ignored."""
    joined = " ".join(normalise(part).lower() for part in parts if part)
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()


class Posting(BaseModel):
    """One opening from one source."""

    source_id: str
    company: str
    title: str
    url: str
    location: str | None = None
    posted_on: date | None = None
    closes_on: date | None = None
    eligibility: str | None = None
    fingerprint: str

    @field_validator("title")
    @classmethod
    def _title_not_blank(cls, value: str) -> str:
        value = normalise(value)
        if not value:
            raise ValueError("must not be blank")
        return value

    @field_validator("company", "source_id", "url")
    @classmethod
    def _not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value
