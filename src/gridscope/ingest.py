"""Archive exact ODRÉ API responses for one UTC day."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
import time
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Callable
from urllib.parse import urlencode

import httpx

DATASET_ID = "eco2mix-national-tr"
API_ENDPOINT = (
    "https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/"
    f"{DATASET_ID}/records"
)
SOURCE_PAGE = f"https://odre.opendatasoft.com/explore/dataset/{DATASET_ID}/api/"
SOURCE_NAME = "RTE éCO2mix via ODRÉ"
LICENSE_NAME = "Licence Ouverte v2.0 (Etalab)"
LICENSE_URL = (
    "https://www.etalab.gouv.fr/wp-content/uploads/2017/04/"
    "ETALAB-Licence-Ouverte-v2.0.pdf"
)
ATTRIBUTION = "RTE — données éCO2mix diffusées par ODRÉ"
PAGE_SIZE = 100
MAX_ATTEMPTS = 3
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


class IngestionError(RuntimeError):
    """Base error for ingestion failures."""


class EmptyResponseError(IngestionError):
    """Raised when the requested period contains no record."""


class IncompleteArchiveError(IngestionError):
    """Raised when an archive directory exists without valid metadata."""


class ProjectedArchiveError(IngestionError):
    """Raised when a legacy archive contains only a source projection."""


@dataclass(frozen=True)
class IngestionResult:
    archive_dir: Path
    metadata_path: Path
    record_count: int
    reused: bool


def parse_utc_date(value: str) -> date:
    """Parse the CLI UTC date with a clear error message."""
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise IngestionError(f"Date invalide {value!r}; format attendu : YYYY-MM-DD") from exc


def archive_directory(root: Path, requested_date: date) -> Path:
    return (
        root
        / "data"
        / "raw"
        / "odre"
        / DATASET_ID
        / f"date={requested_date.isoformat()}"
    )


def _period(requested_date: date) -> tuple[datetime, datetime]:
    start = datetime.combine(requested_date, datetime.min.time(), tzinfo=UTC)
    return start, start + timedelta(days=1)


def _iso_z(value: datetime) -> str:
    return value.astimezone(UTC).isoformat().replace("+00:00", "Z")


def build_request_url(requested_date: date, offset: int = 0) -> str:
    """Build a documented Opendatasoft Explore API v2.1 request."""
    start, end = _period(requested_date)
    where = (
        f"date_heure >= date'{_iso_z(start)}' "
        f"and date_heure < date'{_iso_z(end)}'"
    )
    params = {
        "where": where,
        "order_by": "date_heure asc",
        "limit": PAGE_SIZE,
        "offset": offset,
        "timezone": "UTC",
    }
    return f"{API_ENDPOINT}?{urlencode(params)}"


def _sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _atomic_write(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    temporary_path = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        temporary_path.replace(path)
    except BaseException:
        temporary_path.unlink(missing_ok=True)
        raise


def _validate_existing_archive(archive_dir: Path) -> IngestionResult | None:
    metadata_path = archive_dir / "metadata.json"
    if not archive_dir.exists():
        return None
    if not metadata_path.is_file():
        raise IncompleteArchiveError(
            f"Archive incomplète détectée dans {archive_dir}; intervention manuelle requise"
        )
    try:
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        if metadata.get("raw_projection") != "all":
            raise ProjectedArchiveError(
                f"Archive projetée legacy détectée dans {archive_dir}; "
                "déplacez-la avant de relancer l'ingestion complète"
            )
        for page in metadata["pages"]:
            page_path = archive_dir / page["file"]
            if not page_path.is_file() or _sha256(page_path.read_bytes()) != page["sha256"]:
                raise IncompleteArchiveError(f"Checksum invalide pour {page_path}")
        return IngestionResult(
            archive_dir=archive_dir,
            metadata_path=metadata_path,
            record_count=int(metadata["record_count"]),
            reused=True,
        )
    except ProjectedArchiveError:
        raise
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        raise IncompleteArchiveError(f"Métadonnées invalides dans {metadata_path}") from exc


def _observed_type(value: object) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return type(value).__name__


def _request_page(
    client: httpx.Client,
    url: str,
    sleep: Callable[[float], None],
) -> httpx.Response:
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = client.get(url)
        except httpx.HTTPError as exc:
            if attempt == MAX_ATTEMPTS:
                raise IngestionError(f"Échec réseau après {MAX_ATTEMPTS} tentatives: {exc}") from exc
            sleep(0.25 * attempt)
            continue
        if response.status_code in RETRYABLE_STATUS_CODES and attempt < MAX_ATTEMPTS:
            sleep(0.25 * attempt)
            continue
        try:
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise IngestionError(
                f"API ODRÉ: HTTP {response.status_code} pour {response.request.url}"
            ) from exc
        return response
    raise AssertionError("retry loop exhausted unexpectedly")


def ingest_day(
    root: Path,
    requested_date: date,
    *,
    client: httpx.Client | None = None,
    sleep: Callable[[float], None] = time.sleep,
) -> IngestionResult:
    """Download one UTC day once, preserving every raw API page byte-for-byte."""
    archive_dir = archive_directory(root, requested_date)
    existing = _validate_existing_archive(archive_dir)
    if existing is not None:
        return existing

    archive_dir.parent.mkdir(parents=True, exist_ok=True)
    temporary_dir = Path(
        tempfile.mkdtemp(prefix=f".{archive_dir.name}.", dir=archive_dir.parent)
    )
    owns_client = client is None
    http_client = client or httpx.Client(
        timeout=httpx.Timeout(30.0),
        follow_redirects=True,
        headers={"User-Agent": "GridScope/0.1 (+https://github.com/lucaszub/gridscope)"},
    )
    pages: list[dict[str, object]] = []
    observed_schema: dict[str, set[str]] = {}
    total_count: int | None = None
    fetched_records = 0
    try:
        offset = 0
        while total_count is None or offset < total_count:
            url = build_request_url(requested_date, offset)
            response = _request_page(http_client, url, sleep)
            content = response.content
            try:
                payload = json.loads(content)
                results = payload["results"]
                page_total = int(payload["total_count"])
            except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
                raise IngestionError("Réponse ODRÉ incompatible avec le contrat attendu") from exc
            if not isinstance(results, list):
                raise IngestionError("Le champ ODRÉ 'results' doit être une liste")
            for record in results:
                if not isinstance(record, dict):
                    raise IngestionError("Chaque résultat ODRÉ doit être un objet JSON")
                for field, value in record.items():
                    observed_schema.setdefault(field, set()).add(_observed_type(value))
            if total_count is None:
                total_count = page_total
                if total_count == 0:
                    raise EmptyResponseError(
                        f"Aucune donnée ODRÉ pour la journée UTC {requested_date.isoformat()}"
                    )
            if not results:
                raise IngestionError(
                    f"Pagination interrompue à offset={offset} avant {total_count} résultats"
                )
            page_name = f"page-{len(pages):03d}.json"
            _atomic_write(temporary_dir / page_name, content)
            pages.append(
                {
                    "file": page_name,
                    "offset": offset,
                    "record_count": len(results),
                    "request_url": str(response.request.url),
                    "sha256": _sha256(content),
                }
            )
            fetched_records += len(results)
            offset += len(results)

        if fetched_records != total_count:
            raise IngestionError(
                f"Réponse incomplète: {fetched_records} résultats reçus sur {total_count} annoncés"
            )

        start, end = _period(requested_date)
        metadata = {
            "schema_version": 2,
            "source": SOURCE_NAME,
            "source_page": SOURCE_PAGE,
            "dataset_id": DATASET_ID,
            "endpoint": API_ENDPOINT,
            "requested_start_utc": _iso_z(start),
            "requested_end_utc_exclusive": _iso_z(end),
            "api_timezone": "UTC",
            "dataset_timezone": "Europe/Paris",
            "raw_projection": "all",
            "source_schema": [
                {"name": field, "observed_types": sorted(types)}
                for field, types in sorted(observed_schema.items())
            ],
            "record_count": fetched_records,
            "ingested_at_utc": _iso_z(datetime.now(UTC)),
            "license": {"name": LICENSE_NAME, "url": LICENSE_URL},
            "attribution": ATTRIBUTION,
            "pages": pages,
        }
        _atomic_write(
            temporary_dir / "metadata.json",
            (json.dumps(metadata, ensure_ascii=False, indent=2) + "\n").encode("utf-8"),
        )
        temporary_dir.replace(archive_dir)
        return IngestionResult(
            archive_dir=archive_dir,
            metadata_path=archive_dir / "metadata.json",
            record_count=fetched_records,
            reused=False,
        )
    except BaseException:
        shutil.rmtree(temporary_dir, ignore_errors=True)
        raise
    finally:
        if owns_client:
            http_client.close()
