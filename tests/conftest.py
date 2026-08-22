from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest

from gridscope.ingest import DATASET_ID


@pytest.fixture
def valid_payload() -> dict:
    fixture = Path(__file__).parent / "fixtures" / "eco2mix_valid.json"
    return json.loads(fixture.read_text(encoding="utf-8"))


@pytest.fixture
def requested_date() -> date:
    return date(2026, 8, 20)


@pytest.fixture
def raw_archive(tmp_path: Path, valid_payload: dict, requested_date: date) -> Path:
    from gridscope.ingest import ingest_day
    import httpx

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=valid_payload, request=request)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        result = ingest_day(tmp_path, requested_date, client=client, sleep=lambda _: None)
    assert DATASET_ID in str(result.archive_dir)
    return result.archive_dir
