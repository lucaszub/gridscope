from __future__ import annotations

import subprocess
from pathlib import Path


def test_generated_data_and_secrets_are_ignored() -> None:
    root = Path(__file__).parents[1]
    ignored = [
        "data/raw/example.json",
        "data/curated/example.parquet",
        "data/published/example.json",
        "data/gridscope.duckdb",
        ".env",
    ]
    for candidate in ignored:
        result = subprocess.run(
            ["git", "check-ignore", "--quiet", candidate], cwd=root, check=False
        )
        assert result.returncode == 0, f"{candidate} devrait être ignoré"
