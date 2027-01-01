import json
import logging

from app.core.logging import JsonFormatter, configure_logging


def test_records_render_as_json_with_extra_fields():
    record = logging.LogRecord(
        name="roundone.ingest",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="fetched career page",
        args=(),
        exc_info=None,
    )
    record.fields = {"company": "Acme", "postings": 4}

    payload = json.loads(JsonFormatter().format(record))

    assert payload["level"] == "INFO"
    assert payload["logger"] == "roundone.ingest"
    assert payload["message"] == "fetched career page"
    assert payload["company"] == "Acme"
    assert payload["postings"] == 4
    assert payload["ts"].endswith("+00:00")


def test_configure_logging_is_idempotent():
    configure_logging("WARNING")
    configure_logging("WARNING")

    root = logging.getLogger()

    assert len(root.handlers) == 1
    assert root.level == logging.WARNING
