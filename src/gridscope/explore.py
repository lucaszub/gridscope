"""Prepare the local DuckDB catalog and launch DuckDB UI."""

from __future__ import annotations

import json
import time
import webbrowser
from threading import Event, Thread
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

import duckdb


class NoCuratedDataError(RuntimeError):
    """Raised when exploration is requested before transformation."""


class DuckDBUIError(RuntimeError):
    """Raised when the local DuckDB UI cannot start or stay available."""


class DatabaseBusyError(RuntimeError):
    """Raised when another local process owns the DuckDB database."""


def _sql_string(path: Path) -> str:
    return "'" + str(path.resolve()).replace("'", "''") + "'"


def _complete_raw_pages(root: Path) -> list[Path]:
    pages: list[Path] = []
    for metadata_path in sorted((root / "data" / "raw").glob("**/metadata.json")):
        try:
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            if metadata.get("raw_projection") != "all":
                continue
            pages.extend(metadata_path.parent / page["file"] for page in metadata["pages"])
        except (KeyError, TypeError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Métadonnées raw invalides: {metadata_path}") from exc
    return pages


def prepare_database(
    root: Path,
) -> tuple[duckdb.DuckDBPyConnection, list[Path], list[Path]]:
    parquet_files = sorted((root / "data" / "curated").glob("**/*.parquet"))
    if not parquet_files:
        raise NoCuratedDataError(
            "Aucun Parquet dans data/curated/. Lancez par exemple : "
            "make pipeline DATE=2026-08-20"
        )

    database_path = root / "data" / "gridscope.duckdb"
    database_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        connection = duckdb.connect(str(database_path))
    except duckdb.IOException as exc:
        raise DatabaseBusyError(
            f"Base DuckDB déjà utilisée par un autre processus: {database_path}"
        ) from exc
    connection.execute("SET TimeZone = 'UTC'")
    raw_files = _complete_raw_pages(root)
    if raw_files:
        raw_list = "[" + ", ".join(_sql_string(path) for path in raw_files) + "]"
        connection.execute(
            f"""
            CREATE OR REPLACE VIEW eco2mix_raw AS
            SELECT record.*
            FROM (
                SELECT unnest(results) AS record
                FROM read_json_auto({raw_list}, union_by_name = true)
            )
            """
        )
    parquet_list = "[" + ", ".join(_sql_string(path) for path in parquet_files) + "]"
    connection.execute(
        f"""
        CREATE OR REPLACE VIEW eco2mix_consumption AS
        SELECT
            event_time_utc,
            timezone('Europe/Paris', event_time_utc) AS event_time_local,
            actual_consumption_mw,
            forecast_consumption_mw,
            source,
            ingested_at_utc
        FROM read_parquet({parquet_list}, union_by_name = true)
        """
    )
    connection.execute(
        """
        CREATE OR REPLACE VIEW eco2mix_forecast_errors AS
        SELECT
            *,
            forecast_consumption_mw - actual_consumption_mw AS forecast_error_mw,
            abs(forecast_consumption_mw - actual_consumption_mw) AS absolute_error_mw
        FROM eco2mix_consumption
        """
    )
    connection.execute(
        """
        CREATE OR REPLACE VIEW eco2mix_data_quality AS
        WITH duplicate_times AS (
            SELECT count(*) - count(DISTINCT event_time_utc) AS duplicate_event_time_count
            FROM eco2mix_consumption
        )
        SELECT
            min(event_time_utc) AS minimum_event_time_utc,
            max(event_time_utc) AS maximum_event_time_utc,
            count(*) AS observation_count,
            count(*) FILTER (WHERE event_time_utc IS NULL) AS missing_event_time_count,
            count(*) FILTER (WHERE actual_consumption_mw IS NULL) AS missing_actual_count,
            count(*) FILTER (WHERE forecast_consumption_mw IS NULL) AS missing_forecast_count,
            duplicate_event_time_count
        FROM eco2mix_consumption, duplicate_times
        GROUP BY duplicate_event_time_count
        """
    )
    return connection, parquet_files, raw_files


def available_views(connection: duckdb.DuckDBPyConnection) -> list[str]:
    rows = connection.execute(
        """
        SELECT view_name
        FROM duckdb_views()
        WHERE schema_name = 'main' AND view_name LIKE 'eco2mix_%'
        ORDER BY view_name
        """
    ).fetchall()
    return [row[0] for row in rows]


def ui_is_available(port: int = 4213) -> bool:
    try:
        with urlopen(f"http://localhost:{port}", timeout=1) as response:
            return response.status == 200
    except (URLError, TimeoutError):
        return False


def launch_ui(
    connection: duckdb.DuckDBPyConnection,
    *,
    port: int = 4213,
    open_browser: bool = True,
) -> tuple[str, Thread, Event, list[BaseException]]:
    connection.execute("INSTALL ui")
    connection.execute("LOAD ui")
    connection.execute(f"SET ui_local_port = {int(port)}")
    url = f"http://localhost:{port}"
    stopping = Event()
    errors: list[BaseException] = []

    def run_server() -> None:
        try:
            connection.execute("CALL start_ui_server()")
        except BaseException as exc:
            if not stopping.is_set():
                errors.append(exc)

    thread = Thread(target=run_server, name="duckdb-ui", daemon=True)
    thread.start()
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        if errors:
            raise DuckDBUIError(f"DuckDB UI n'a pas démarré: {errors[0]}") from errors[0]
        try:
            with urlopen(url, timeout=1) as response:
                if response.status == 200:
                    break
        except URLError:
            time.sleep(0.1)
    else:
        stopping.set()
        connection.interrupt()
        thread.join(timeout=5)
        raise DuckDBUIError(f"DuckDB UI ne répond pas après 30 secondes sur {url}")

    if open_browser:
        webbrowser.open(url)
    return url, thread, stopping, errors


def serve_ui(
    connection: duckdb.DuckDBPyConnection,
    url: str,
    thread: Thread,
    stopping: Event,
    errors: list[BaseException],
) -> None:
    print(f"DuckDB UI disponible sur {url}", flush=True)
    print("Arrêt : Ctrl+C", flush=True)
    try:
        while True:
            if errors:
                raise DuckDBUIError(f"DuckDB UI s'est arrêté avec une erreur: {errors[0]}")
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nArrêt de DuckDB UI.", flush=True)
    finally:
        stopping.set()
        if thread.is_alive():
            connection.interrupt()
            thread.join(timeout=5)
        else:
            connection.execute("CALL stop_ui_server()")
        connection.close()
