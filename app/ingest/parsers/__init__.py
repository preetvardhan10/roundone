"""Parsers turn a fetched page into postings.

A source names its parser in its config. ``generic`` is the heuristic that reads
a career page; a site that needs its own selectors gets its own module and a
name of its own.
"""

from __future__ import annotations

from collections.abc import Callable

from app.ingest.models import Posting
from app.ingest.parsers.career_page import parse_career_page
from app.ingest.sources import SourceConfig

Parser = Callable[[str, SourceConfig], list[Posting]]


class UnknownParserError(LookupError):
    """A source names a parser that does not exist."""


PARSERS: dict[str, Parser] = {
    "generic": parse_career_page,
}


def get_parser(name: str) -> Parser:
    """Look up a parser by the name a source config uses."""
    try:
        return PARSERS[name]
    except KeyError:
        known = ", ".join(sorted(PARSERS))
        raise UnknownParserError(f"unknown parser '{name}' (known: {known})") from None
