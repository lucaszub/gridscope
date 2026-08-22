from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest

from gridscope.explore import NoCuratedDataError, available_views, prepare_database
from gridscope.transform import transform_day


def test_prepare_database_requires_parquet(tmp_path: Path) -> None:
    with pytest.raises(NoCuratedDataError, match="Aucun Parquet"):
        prepare_database(tmp_path)


def test_prepare_database_creates_queryable_views(
    tmp_path: Path, requested_date, raw_archive
) -> None:
    transform_day(tmp_path, requested_date)
    connection, files, raw_files = prepare_database(tmp_path)
    try:
        assert len(files) == 1
        assert len(raw_files) == 1
        assert available_views(connection) == [
            "eco2mix_consumption",
            "eco2mix_data_quality",
            "eco2mix_forecast_errors",
            "eco2mix_raw",
        ]
        raw_columns = {
            row[0] for row in connection.execute("DESCRIBE eco2mix_raw").fetchall()
        }
        assert raw_columns >= {
            "date_heure",
            "consommation",
            "prevision_j",
            "prevision_j1",
            "nucleaire",
            "eolien",
            "taux_co2",
        }
        assert connection.execute("SELECT count(*) FROM eco2mix_raw").fetchone()[0] == 4
        assert connection.execute("SELECT count(*) FROM eco2mix_consumption").fetchone()[0] == 4
        first_times = connection.execute(
            """
            SELECT event_time_utc, event_time_local
            FROM eco2mix_consumption
            ORDER BY event_time_utc
            LIMIT 1
            """
        ).fetchone()
        assert first_times == (
            datetime(2026, 8, 20, 0, 0, tzinfo=UTC),
            datetime(2026, 8, 20, 2, 0),
        )
        quality = connection.execute("SELECT * FROM eco2mix_data_quality").fetchone()
        assert quality[2] == 4
    finally:
        connection.close()
