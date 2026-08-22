"""Normalize archived ODRÉ responses into a deterministic Parquet dataset."""

from __future__ import annotations

import hashlib
import json
import tempfile
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import polars as pl

from gridscope.ingest import DATASET_ID, SOURCE_NAME, archive_directory

REQUIRED_SOURCE_FIELDS = ("date_heure", "consommation", "prevision_j", "prevision_j1")


class TransformationError(RuntimeError):
    """Raised when raw data cannot be safely normalized."""


@dataclass(frozen=True)
class TransformationResult:
    parquet_path: Path
    quality_path: Path
    record_count: int
    reused: bool


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_archive(root: Path, requested_date: date) -> tuple[list[dict[str, object]], dict]:
    archive_dir = archive_directory(root, requested_date)
    metadata_path = archive_dir / "metadata.json"
    if not metadata_path.is_file():
        raise TransformationError(
            f"Archive absente pour {requested_date}; lancer d'abord make ingest DATE={requested_date}"
        )
    try:
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        records: list[dict[str, object]] = []
        for page in metadata["pages"]:
            page_path = archive_dir / page["file"]
            if _sha256(page_path) != page["sha256"]:
                raise TransformationError(f"Checksum brut invalide: {page_path}")
            payload = json.loads(page_path.read_bytes())
            records.extend(payload["results"])
    except (KeyError, TypeError, json.JSONDecodeError) as exc:
        raise TransformationError(f"Archive brute incompatible: {archive_dir}") from exc
    if not records:
        raise TransformationError(f"Archive brute vide: {archive_dir}")
    return records, metadata


def _validate_records(records: list[dict[str, object]]) -> None:
    required = set(REQUIRED_SOURCE_FIELDS)
    for index, record in enumerate(records):
        missing = required.difference(record)
        if missing:
            raise TransformationError(
                f"Enregistrement {index}: champs obligatoires absents: {sorted(missing)}"
            )
        if not isinstance(record["date_heure"], str):
            raise TransformationError(f"Enregistrement {index}: date_heure doit être une chaîne")
        for field in ("consommation", "prevision_j", "prevision_j1"):
            value = record[field]
            if value is not None and (not isinstance(value, int) or isinstance(value, bool)):
                raise TransformationError(
                    f"Enregistrement {index}: {field} doit être un entier MW ou null"
                )


def _normalized_frame(records: list[dict[str, object]], ingested_at: str) -> pl.DataFrame:
    _validate_records(records)
    try:
        raw = pl.DataFrame(records)
        frame = raw.select(
            pl.col("date_heure")
            .str.to_datetime(strict=True, time_zone="UTC")
            .alias("event_time_utc"),
            pl.col("date_heure")
            .str.to_datetime(strict=True, time_zone="UTC")
            .dt.convert_time_zone("Europe/Paris")
            .alias("event_time_local"),
            pl.col("consommation").cast(pl.Int64, strict=True).alias("actual_consumption_mw"),
            pl.col("prevision_j")
            .cast(pl.Int64, strict=True)
            .alias("forecast_consumption_mw"),
            pl.lit(SOURCE_NAME).alias("source"),
            pl.lit(ingested_at)
            .str.to_datetime(strict=True, time_zone="UTC")
            .alias("ingested_at_utc"),
        ).sort("event_time_utc")
    except (pl.exceptions.PolarsError, ValueError) as exc:
        raise TransformationError(f"Type ou timestamp source invalide: {exc}") from exc

    duplicate_count = int(frame.select(pl.col("event_time_utc").is_duplicated().sum()).item())
    if duplicate_count:
        raise TransformationError(
            f"{duplicate_count} observation(s) possèdent un timestamp dupliqué; aucune correction automatique"
        )
    return frame


def curated_path(root: Path, requested_date: date) -> Path:
    return (
        root
        / "data"
        / "curated"
        / DATASET_ID
        / f"date={requested_date.isoformat()}"
        / "consumption.parquet"
    )


def transform_day(root: Path, requested_date: date) -> TransformationResult:
    records, metadata = _load_archive(root, requested_date)
    frame = _normalized_frame(records, metadata["ingested_at_utc"])
    output_path = curated_path(root, requested_date)
    quality_path = output_path.with_name("quality.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.NamedTemporaryFile(
        dir=output_path.parent, prefix=".consumption.", suffix=".parquet", delete=False
    ) as temporary:
        temporary_path = Path(temporary.name)
    try:
        frame.write_parquet(
            temporary_path,
            compression="zstd",
            statistics=True,
            row_group_size=100_000,
        )
        new_checksum = _sha256(temporary_path)
        if output_path.exists() and _sha256(output_path) == new_checksum:
            temporary_path.unlink()
            reused = True
        else:
            temporary_path.replace(output_path)
            reused = False
    finally:
        temporary_path.unlink(missing_ok=True)

    null_counts = frame.null_count().row(0, named=True)
    quality = {
        "schema_version": 1,
        "dataset_id": DATASET_ID,
        "requested_date_utc": requested_date.isoformat(),
        "record_count": frame.height,
        "duplicate_event_time_count": 0,
        "null_counts": null_counts,
        "minimum_event_time_utc": frame["event_time_utc"].min().isoformat(),
        "maximum_event_time_utc": frame["event_time_utc"].max().isoformat(),
        "parquet_sha256": _sha256(output_path),
        "source_archive": str(archive_directory(root, requested_date).relative_to(root)),
        "columns": {name: str(dtype) for name, dtype in frame.schema.items()},
    }
    quality_path.write_text(
        json.dumps(quality, ensure_ascii=False, indent=2, default=str) + "\n",
        encoding="utf-8",
    )
    return TransformationResult(
        parquet_path=output_path,
        quality_path=quality_path,
        record_count=frame.height,
        reused=reused,
    )
