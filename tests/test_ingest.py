from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest

from gridscope.ingest import (
    EmptyResponseError,
    IngestionError,
    ProjectedArchiveError,
    ingest_day,
)


def test_valid_response_is_archived_with_metadata(
    tmp_path: Path, requested_date, valid_payload: dict
) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=valid_payload, request=request)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        result = ingest_day(tmp_path, requested_date, client=client, sleep=lambda _: None)

    metadata = json.loads(result.metadata_path.read_text(encoding="utf-8"))
    assert result.record_count == 4
    assert result.reused is False
    assert metadata["requested_start_utc"] == "2026-08-20T00:00:00Z"
    assert metadata["record_count"] == 4
    assert metadata["raw_projection"] == "all"
    assert "select=" not in metadata["pages"][0]["request_url"]
    assert {field["name"] for field in metadata["source_schema"]} >= {
        "date_heure",
        "consommation",
        "nucleaire",
        "eolien",
        "taux_co2",
    }
    assert len(metadata["pages"][0]["sha256"]) == 64
    raw_payload = json.loads((result.archive_dir / "page-000.json").read_text(encoding="utf-8"))
    assert raw_payload["results"][0]["nucleaire"] == 40123


def test_empty_response_fails(tmp_path: Path, requested_date) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"total_count": 0, "results": []}, request=request)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(EmptyResponseError, match="Aucune donnée"):
            ingest_day(tmp_path, requested_date, client=client, sleep=lambda _: None)


def test_http_error_is_bounded(tmp_path: Path, requested_date) -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(503, request=request)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(IngestionError, match="HTTP 503"):
            ingest_day(tmp_path, requested_date, client=client, sleep=lambda _: None)
    assert calls == 3


def test_second_ingestion_reuses_archive(
    tmp_path: Path, requested_date, valid_payload: dict
) -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(200, json=valid_payload, request=request)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        first = ingest_day(tmp_path, requested_date, client=client, sleep=lambda _: None)
        second = ingest_day(tmp_path, requested_date, client=client, sleep=lambda _: None)
    assert first.reused is False
    assert second.reused is True
    assert calls == 1


def test_legacy_projected_archive_is_not_silently_reused(
    tmp_path: Path, requested_date, valid_payload: dict
) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=valid_payload, request=request)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        result = ingest_day(tmp_path, requested_date, client=client, sleep=lambda _: None)
        metadata = json.loads(result.metadata_path.read_text(encoding="utf-8"))
        metadata.pop("raw_projection")
        result.metadata_path.write_text(json.dumps(metadata), encoding="utf-8")
        with pytest.raises(ProjectedArchiveError, match="Archive projetée legacy"):
            ingest_day(tmp_path, requested_date, client=client, sleep=lambda _: None)
