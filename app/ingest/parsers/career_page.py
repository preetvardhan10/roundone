"""Read postings out of a company career page.

Career pages are hand-built, so the heuristic is deliberately plain: keep the
links that point at a job (a job-ish URL path, or a job-ish anchor label), drop
the navigation, resolve relative links, and let the same opening listed twice
collapse into one posting.
"""

from __future__ import annotations

import re
from html.parser import HTMLParser
from urllib.parse import urljoin

from app.ingest.models import Posting, fingerprint, normalise
from app.ingest.sources import SourceConfig

JOB_URL = re.compile(
    r"(?:^|/)(?:jobs?|careers?|openings?|positions?|roles?|vacanc(?:y|ies)|apply)(?:/|$|\?|-)",
    re.IGNORECASE,
)
JOB_LABEL = re.compile(
    r"\b(engineer|developer|analyst|intern|internship|scientist|designer|manager|"
    r"architect|consultant|associate|trainee|sde|swe|hiring)\b",
    re.IGNORECASE,
)
NAV_LABELS = frozenset(
    {
        "home",
        "about",
        "about us",
        "contact",
        "contact us",
        "login",
        "log in",
        "sign in",
        "sign up",
        "privacy",
        "privacy policy",
        "terms",
        "blog",
        "press",
        "news",
        "careers",
        "careers home",
        "view all",
        "see all",
        "back",
        "menu",
        "cookie policy",
        "skip to content",
    }
)
MAX_TITLE = 140


class _AnchorCollector(HTMLParser):
    """Collect every anchor with its label and optional ``data-location``."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.anchors: list[dict[str, str | None]] = []
        self._open: dict[str, object] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "a":
            return
        attributes = dict(attrs)
        self._open = {
            "href": attributes.get("href") or "",
            "location": attributes.get("data-location"),
            "text": [],
        }

    def handle_data(self, data: str) -> None:
        if self._open is not None:
            self._open["text"].append(data)  # type: ignore[union-attr]

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._open is not None:
            self.anchors.append(
                {
                    "href": str(self._open["href"]),
                    "location": self._open["location"],  # type: ignore[dict-item]
                    "text": "".join(self._open["text"]),  # type: ignore[arg-type]
                }
            )
            self._open = None


def parse_career_page(html: str, source: SourceConfig) -> list[Posting]:
    """Return the postings this page links to, in page order."""
    collector = _AnchorCollector()
    collector.feed(html)

    postings: list[Posting] = []
    seen: set[str] = set()

    for anchor in collector.anchors:
        href = str(anchor["href"]).strip()
        label = normalise(str(anchor["text"]))
        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue
        if not _looks_like_a_job(href, label):
            continue

        url = urljoin(str(source.url), href)
        if url in seen:
            continue
        seen.add(url)

        location = anchor["location"]
        postings.append(
            Posting(
                source_id=source.id,
                company=source.company,
                title=label,
                url=url,
                location=normalise(str(location)) if location else None,
                fingerprint=fingerprint(source.company, label, str(location or "")),
            )
        )

    return postings


def _looks_like_a_job(href: str, label: str) -> bool:
    if not label or len(label) > MAX_TITLE:
        return False
    if label.lower() in NAV_LABELS:
        return False
    return bool(JOB_URL.search(href) or JOB_LABEL.search(label))
