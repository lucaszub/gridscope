from __future__ import annotations

import json
from pathlib import Path

import polars as pl
import pytest

from gridscope.transform import TransformationError, transform_day


def _rewrite_first_page(raw_archive: Path, mutate) -> None:
    metadata_path = raw_archive / "metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    page_path = raw_archive / metadata["pages"][0]["file"]
    payload = json.loads(page_path.read_text(encoding="utf-8"))
    mutate(payload)
    content = (json.dumps(payload) + "\n").encode()
    page_path.write_bytes(content)
    import hashlib

    metadata["pages"][0]["sha256"] = hashlib.sha256(content).hexdigest()
    metadata_path.write_text(json.dumps(metadata), encoding="utf-8")


def test_parquet_generation_and_idempotence(tmp_path: Path, requested_date, raw_archive) -> None:
    first = transform_day(tmp_path, requested_date)
    first_checksum = first.quality_path.read_text(encoding="utf-8")
    second = transform_day(tmp_path, requested_date)

    frame = pl.read_parquet(first.parquet_path)
    assert first.record_count == 4
    assert second.reused is True
    assert first_checksum == second.quality_path.read_text(encoding="utf-8")
    assert frame.columns == [
        "event_time_utc",
        "event_time_local",
        "actual_consumption_mw",
        "forecast_consumption_mw",
        "source",
        "ingested_at_utc",
    ]
    assert frame["forecast_consumption_mw"].null_count() == 1


def test_required_field_missing_fails(tmp_path: Path, requested_date, raw_archive) -> None:
    _rewrite_first_page(raw_archive, lambda payload: payload["results"][0].pop("consommation"))
    with pytest.raises(TransformationError, match="champs obligatoires absents"):
        transform_day(tmp_path, requested_date)


def test_duplicate_timestamp_fails(tmp_path: Path, requested_date, raw_archive) -> None:
    def duplicate(payload):
        payload["results"][1]["date_heure"] = payload["results"][0]["date_heure"]

    _rewrite_first_page(raw_archive, duplicate)
    with pytest.raises(TransformationError, match="timestamp dupliqué"):
        transform_day(tmp_path, requested_date)


def test_invalid_timestamp_fails(tmp_path: Path, requested_date, raw_archive) -> None:
    def invalidate(payload):
        payload["results"][0]["date_heure"] = "not-a-timestamp"

    _rewrite_first_page(raw_archive, invalidate)
    with pytest.raises(TransformationError, match="timestamp source invalide"):
        transform_day(tmp_path, requested_date)
