"""Command-line entry point for the local GridScope slice."""

from __future__ import annotations

import argparse
import sys
import webbrowser
from pathlib import Path

from gridscope.explore import (
    DatabaseBusyError,
    DuckDBUIError,
    NoCuratedDataError,
    available_views,
    launch_ui,
    prepare_database,
    serve_ui,
    ui_is_available,
)
from gridscope.ingest import IngestionError, ingest_day, parse_utc_date
from gridscope.transform import TransformationError, transform_day


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="gridscope")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help=argparse.SUPPRESS)
    subparsers = parser.add_subparsers(dest="command", required=True)

    for name in ("ingest", "transform", "pipeline"):
        command = subparsers.add_parser(name)
        command.add_argument("--date", required=True, help="Journée UTC au format YYYY-MM-DD")

    explore = subparsers.add_parser("explore")
    explore.add_argument("--port", type=int, default=4213)
    explore.add_argument("--no-browser", action="store_true")
    explore.add_argument("--prepare-only", action="store_true")
    return parser


def _run_ingestion(root: Path, date_value: str) -> None:
    result = ingest_day(root, parse_utc_date(date_value))
    action = "Archive réutilisée" if result.reused else "Archive créée"
    print(f"{action}: {result.archive_dir.relative_to(root)} ({result.record_count} lignes)")


def _run_transformation(root: Path, date_value: str) -> None:
    result = transform_day(root, parse_utc_date(date_value))
    action = "Parquet inchangé" if result.reused else "Parquet écrit"
    print(f"{action}: {result.parquet_path.relative_to(root)} ({result.record_count} lignes)")
    print(f"Qualité: {result.quality_path.relative_to(root)}")


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    root = args.root.resolve()
    try:
        if args.command == "ingest":
            _run_ingestion(root, args.date)
        elif args.command == "transform":
            _run_transformation(root, args.date)
        elif args.command == "pipeline":
            _run_ingestion(root, args.date)
            _run_transformation(root, args.date)
        elif args.command == "explore":
            try:
                connection, files, raw_files = prepare_database(root)
            except DatabaseBusyError:
                url = f"http://localhost:{args.port}"
                if not ui_is_available(args.port):
                    raise
                print(f"DuckDB UI est déjà active sur {url}")
                if not args.no_browser and not args.prepare_only:
                    webbrowser.open(url)
                return 0
            views = available_views(connection)
            print(f"Parquet détectés: {len(files)}")
            print(f"Pages raw complètes détectées: {len(raw_files)}")
            print("Vues disponibles: " + ", ".join(views))
            if args.prepare_only:
                connection.close()
            else:
                url, thread, stopping, errors = launch_ui(
                    connection, port=args.port, open_browser=not args.no_browser
                )
                serve_ui(connection, url, thread, stopping, errors)
        return 0
    except (
        IngestionError,
        TransformationError,
        NoCuratedDataError,
        DuckDBUIError,
        DatabaseBusyError,
    ) as exc:
        print(f"Erreur: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
