from pathlib import Path

import pytest

from app.ingest.parsers import UnknownParserError, get_parser
from app.ingest.parsers.career_page import parse_career_page
from app.ingest.sources import SourceConfig

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def source() -> SourceConfig:
    return SourceConfig(
        id="acme-careers",
        company="Acme Corp",
        kind="career_page",
        url="https://acme.example/careers",
    )


@pytest.fixture
def page() -> str:
    return (FIXTURES / "careers" / "acme.html").read_text(encoding="utf-8")


def test_extracts_the_job_links_in_page_order(page, source):
    titles = [posting.title for posting in parse_career_page(page, source)]

    assert titles == [
        "Backend Engineer",
        "Data Analyst",
        "SDE Intern",
        "Design Lead, Growth",
        "Product Manager",
    ]


def test_navigation_links_are_ignored(page, source):
    urls = {posting.url for posting in parse_career_page(page, source)}

    assert "https://acme.example/about" not in urls
    assert "https://acme.example/privacy" not in urls


def test_relative_links_resolve_against_the_source(page, source):
    postings = parse_career_page(page, source)
    backend = next(p for p in postings if p.title == "Backend Engineer")

    assert backend.url == "https://acme.example/careers/jobs/backend-engineer"


def test_absolute_links_are_kept(page, source):
    postings = parse_career_page(page, source)
    intern = next(p for p in postings if p.title == "SDE Intern")

    assert intern.url == "https://jobs.acme.example/positions/sde-intern"


def test_the_same_opening_listed_twice_appears_once(page, source):
    postings = parse_career_page(page, source)

    assert sum(1 for p in postings if p.title == "Backend Engineer") == 1


def test_titles_are_whitespace_normalised(page, source):
    postings = parse_career_page(page, source)

    assert any(p.title == "Data Analyst" for p in postings)


def test_location_comes_from_the_data_attribute(page, source):
    postings = parse_career_page(page, source)
    backend = next(p for p in postings if p.title == "Backend Engineer")

    assert backend.location == "Bengaluru"


def test_fingerprints_are_stable_across_spacing_and_case(page, source):
    first = parse_career_page(page, source)
    second = parse_career_page(page.replace("Data   Analyst", "data analyst"), source)

    def prints(postings):
        return {p.fingerprint for p in postings}

    assert prints(first) == prints(second)


def test_an_empty_page_yields_nothing(source):
    assert parse_career_page("<html><body><p>No openings</p></body></html>", source) == []


def test_the_registry_returns_the_generic_parser():
    assert get_parser("generic") is parse_career_page


def test_an_unknown_parser_is_reported():
    with pytest.raises(UnknownParserError, match="greenhouse"):
        get_parser("greenhouse")
