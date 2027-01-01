import json
from pathlib import Path

import pytest

from app.ingest.sources import (
    SourceConfig,
    SourceConfigError,
    SourceKind,
    load_source,
    load_sources,
)

VALID = {
    "id": "acme-careers",
    "company": "Acme Corp",
    "kind": "career_page",
    "url": "https://acme.example/careers",
    "poll_minutes": 360,
    "parser": "generic",
}


def write_source(directory, name, payload):
    path = directory / name
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def test_loads_a_valid_source(tmp_path):
    path = write_source(tmp_path, "acme.json", VALID)

    source = load_source(path)

    assert source.id == "acme-careers"
    assert source.company == "Acme Corp"
    assert source.kind is SourceKind.CAREER_PAGE
    assert str(source.url).startswith("https://acme.example/careers")
    assert source.poll_minutes == 360


def test_defaults_apply_when_optional_fields_are_missing(tmp_path):
    payload = {k: v for k, v in VALID.items() if k not in {"poll_minutes", "parser"}}
    path = write_source(tmp_path, "acme.json", payload)

    source = load_source(path)

    assert source.poll_minutes == 360
    assert source.parser == "generic"


def test_error_names_the_offending_file(tmp_path):
    payload = {**VALID, "kind": "job_board"}
    path = write_source(tmp_path, "broken.json", payload)

    with pytest.raises(SourceConfigError) as excinfo:
        load_source(path)

    assert "broken.json" in str(excinfo.value)
    assert "kind" in str(excinfo.value)


def test_rejects_a_non_slug_id(tmp_path):
    path = write_source(tmp_path, "acme.json", {**VALID, "id": "Acme Careers"})

    with pytest.raises(SourceConfigError, match="id"):
        load_source(path)


def test_rejects_a_poll_interval_below_the_floor(tmp_path):
    path = write_source(tmp_path, "acme.json", {**VALID, "poll_minutes": 1})

    with pytest.raises(SourceConfigError, match="poll_minutes"):
        load_source(path)


def test_rejects_malformed_json(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{not json", encoding="utf-8")

    with pytest.raises(SourceConfigError, match="not valid JSON"):
        load_source(path)


def test_loads_a_directory_keyed_by_id(tmp_path):
    write_source(tmp_path, "acme.json", VALID)
    write_source(tmp_path, "college.json", {**VALID, "id": "example-college", "kind": "circular"})

    sources = load_sources(tmp_path)

    assert set(sources) == {"acme-careers", "example-college"}
    assert isinstance(sources["example-college"], SourceConfig)


def test_duplicate_ids_across_files_are_rejected(tmp_path):
    write_source(tmp_path, "acme.json", VALID)
    write_source(tmp_path, "acme-copy.json", VALID)

    with pytest.raises(SourceConfigError, match="duplicate source id 'acme-careers'"):
        load_sources(tmp_path)


def test_missing_directory_is_reported(tmp_path):
    with pytest.raises(SourceConfigError, match="does not exist"):
        load_sources(tmp_path / "nope")


def test_the_shipped_sources_load():
    sources = load_sources(Path("data/sources"))

    assert "acme-careers" in sources
    assert all(source.company for source in sources.values())
